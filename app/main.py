import os
import io
import json
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.config import get_settings
from app.rag.ingest import IngestResult, ingest_pdf_to_chroma, get_or_reset_collection
from app.rag.retrieve import is_index_present, query_collection
from app.rag.generate import generate_answer

# Directories
ROOT_DIR = Path(__file__).resolve().parents[1]
settings = get_settings()
DATA_DIR = ROOT_DIR / settings.data_dir
CHROMA_DIR = DATA_DIR / settings.chroma_subdir
MODELS_DIR = DATA_DIR / settings.models_subdir
STATIC_DIR = ROOT_DIR / "app" / "static"

# Ensure directories exist
for d in [DATA_DIR, CHROMA_DIR, MODELS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

app = FastAPI(title=settings.app_name)

# CORS from settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Mount static UI with caching headers
class CachedStaticFiles(StaticFiles):
    def is_not_modified(self, response_headers, request_headers):
        return super().is_not_modified(response_headers, request_headers)

static_files = CachedStaticFiles(directory=str(STATIC_DIR), html=True)
app.mount("/", static_files, name="static")


# Security/cache headers (API only)
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


# Warmup embedder at startup
@app.on_event("startup")
async def _warmup():
    try:
        from app.rag.ingest import _get_embedder  # lazy import
        _ = _get_embedder()
    except Exception:
        pass


class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5


class QueryCitation(BaseModel):
    article: Optional[str] = None
    page: Optional[int] = None
    quote: Optional[str] = None
    chunk_id: Optional[str] = None


class QueryRetrieved(BaseModel):
    chunk_id: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    steps: List[str]
    citations: List[QueryCitation]
    retrieved: List[QueryRetrieved]


@app.get("/api/health")
def health():
    present = is_index_present(str(CHROMA_DIR), collection_name="constitution")
    return {"status": "ok", "index_present": present}


@app.post("/api/ingest")
async def ingest(request: Request, file: UploadFile = File(...), replace: Optional[bool] = Form(default=True)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Unsupported file type. Please upload a PDF.")

    # Size limit
    content_length = 0
    try:
        content_length = int(request.headers.get("content-length", "0"))
    except Exception:
        content_length = 0
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if content_length and content_length > max_bytes:
        raise HTTPException(status_code=413, detail=f"File too large. Max {settings.max_upload_mb}MB")

    pdf_bytes = await file.read()
    if len(pdf_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File too large. Max {settings.max_upload_mb}MB")

    if replace:
        get_or_reset_collection(str(CHROMA_DIR), collection_name="constitution")

    try:
        result: IngestResult = ingest_pdf_to_chroma(
            pdf_bytes=pdf_bytes,
            source_name=file.filename,
            chroma_path=str(CHROMA_DIR),
            collection_name="constitution",
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")

    return {"message": "ingested", "num_pages": result.num_pages, "num_chunks": result.num_chunks}


@app.post("/api/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    if not req.query or not req.query.strip():
        raise HTTPException(status_code=422, detail="Query text is required")

    # Retrieve
    try:
        retrieved = query_collection(
            query_text=req.query.strip(),
            chroma_path=str(CHROMA_DIR),
            collection_name="constitution",
            top_k=max(1, min(req.top_k or 5, 20)),
        )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Index not found. Please ingest the PDF first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {e}")

    # Generate
    try:
        model_answer = generate_answer(
            query=req.query.strip(),
            retrieved_chunks=retrieved,
            models_dir=str(MODELS_DIR),
        )
    except Exception as e:
        # Fallback: minimal answer based on retrieved content
        model_answer = {
            "answer": "I found relevant sections in the Constitution. Please review the citations below.",
            "steps": [
                "Review the cited Articles and ensure your situation matches.",
                "Document your situation and any interactions.",
                "Consult a qualified legal professional if the matter is critical."
            ],
            "citations": [
                {
                    "article": rc.metadata.get("article"),
                    "page": rc.metadata.get("page"),
                    "quote": (rc.text[:200] + "...") if rc.text else None,
                    "chunk_id": rc.id,
                }
                for rc in retrieved
            ],
        }

    response = QueryResponse(
        answer=model_answer.get("answer", ""),
        steps=model_answer.get("steps", []),
        citations=[
            QueryCitation(
                article=c.get("article"),
                page=c.get("page"),
                quote=c.get("quote"),
                chunk_id=c.get("chunk_id"),
            )
            for c in model_answer.get("citations", [])
        ],
        retrieved=[
            QueryRetrieved(chunk_id=rc.id, score=rc.score) for rc in retrieved
        ],
    )
    return response 