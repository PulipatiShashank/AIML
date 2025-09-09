from __future__ import annotations

import io
import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import List, Tuple

import chromadb
from chromadb.api.types import Documents, Embeddings, IDs, Metadatas
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


_EMBEDDER = None


def _get_embedder() -> SentenceTransformer:
    global _EMBEDDER
    if _EMBEDDER is None:
        _EMBEDDER = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _EMBEDDER


@dataclass
class IngestResult:
    num_pages: int
    num_chunks: int


@dataclass
class RetrievedChunk:
    id: str
    text: str
    score: float
    metadata: dict


def get_or_reset_collection(chroma_path: str, collection_name: str) -> None:
    client = chromadb.PersistentClient(path=chroma_path)
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    client.create_collection(collection_name)


def _extract_pdf_texts(pdf_bytes: bytes) -> List[Tuple[int, str]]:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    texts: List[Tuple[int, str]] = []
    for i, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        texts.append((i + 1, text))  # 1-based page number
    return texts


def _maybe_article(text: str) -> str | None:
    # Heuristic extraction of Article reference if present
    m = re.search(r"Article\s+([0-9A-Za-z]+)", text, flags=re.IGNORECASE)
    return f"Article {m.group(1)}" if m else None


def _chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = end - chunk_overlap
        if start < 0:
            start = 0
    return chunks


def ingest_pdf_to_chroma(
    pdf_bytes: bytes,
    source_name: str,
    chroma_path: str,
    collection_name: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> IngestResult:
    if not pdf_bytes:
        raise ValueError("Empty PDF input")

    texts_by_page = _extract_pdf_texts(pdf_bytes)
    num_pages = len(texts_by_page)

    docs: Documents = []
    metadatas: Metadatas = []
    ids: IDs = []

    for page_num, text in texts_by_page:
        chunks = _chunk_text(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        for idx, chunk in enumerate(chunks):
            chunk_id = str(uuid.uuid4())
            ids.append(chunk_id)
            docs.append(chunk)
            metadatas.append(
                {
                    "source": source_name,
                    "page": page_num,
                    "chunk_index": idx,
                    "article": _maybe_article(chunk),
                    "created_at": datetime.utcnow().isoformat(),
                }
            )

    embedder = _get_embedder()
    vectors: Embeddings = embedder.encode(list(docs), convert_to_numpy=True).tolist()

    client = chromadb.PersistentClient(path=chroma_path)
    collection = client.get_or_create_collection(collection_name)
    if len(docs) > 0:
        collection.add(ids=ids, documents=docs, metadatas=metadatas, embeddings=vectors)

    return IngestResult(num_pages=num_pages, num_chunks=len(docs)) 