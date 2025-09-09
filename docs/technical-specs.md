# Technical Specifications

## Overview
A local Retrieval-Augmented Generation (RAG) system: ingest the Indian Constitution PDF, embed and index text, then answer questions by retrieving relevant chunks and prompting a local LLM to produce guided, cited responses.

## Architecture
- Ingestion
  - Extract text from PDF (pypdf)
  - Split into chunks (target ~1,000 chars, 200 overlap)
  - Compute embeddings (sentence-transformers `all-MiniLM-L6-v2`)
  - Upsert into Chroma collection `constitution`
- Retrieval
  - k-NN search (top_k default 5)
  - Build a grounded prompt with citations
- Generation
  - GPT4All local model (CPU) to produce final answer with steps + citations
- UI
  - Single-page static HTML/JS served by FastAPI
  - Calls backend APIs for ingestion and query

## Tech Stack (Free + Local)
- Python: 3.10–3.12 (recommended 3.11)
- Backend: FastAPI, Uvicorn
- Vector DB: Chroma (local persistence)
- Embeddings: sentence-transformers `all-MiniLM-L6-v2` (384-dim)
- LLM Runtime: GPT4All with a small instruct model, e.g.:
  - `Phi-3-mini-4k-instruct.Q4_0.gguf` (fast, small)
  - or `Mistral-7B-Instruct.Q4_0.gguf` (larger, slower)
- PDF Parsing: pypdf
- Optional templating: Jinja2 for serving static page

## Directory Layout (planned)
- `app/`
  - `main.py` (FastAPI app, routes)
  - `rag/` (ingestion, retrieval, generation utilities)
  - `static/` (index.html, script.js, styles.css)
- `data/`
  - `source_pdfs/` (uploaded Constitution PDF)
  - `chroma/` (Chroma persistence)
  - `models/` (GPT4All downloads, optional cache)
- `docs/` (this folder)

## Windows Setup (No Paid Services)
1. Install Python 3.11 from the Microsoft Store or python.org
2. Open PowerShell in project root
3. Create venv and activate
   - `python -m venv .venv`
   - `.\.venv\Scripts\activate`
4. Install dependencies
   - `pip install fastapi uvicorn[standard] chromadb sentence-transformers gpt4all pypdf pydantic numpy python-multipart jinja2`
5. First run will download the LLM model on demand (free). Keep internet for the initial download; fully offline afterwards.

## Running (planned)
- Start API: `uvicorn app.main:app --reload`
- Open UI: navigate to `http://localhost:8000`

## Prompts
- System prompt enforces:
  - Cite Articles and page numbers
  - Provide actionable, numbered steps
  - If unsure, say so and request clarification
  - Always include a brief disclaimer “This is not legal advice.”

## Retrieval Settings
- `chunk_size`: ~1000 characters
- `chunk_overlap`: ~200 characters
- `embedding_model`: `all-MiniLM-L6-v2`
- `top_k`: 5 (configurable)

## Error Handling
- Ingestion errors: invalid/missing file → clear message; no crash
- Query with empty index: instruct user to ingest first
- Timeout handling for slow CPUs with friendly notices

## Security & Privacy
- No external API calls during inference
- Local vector DB and files under `data/`
- CORS restricted to local origin by default

## Alternatives Considered
- Ollama for local LLM hosting (also free, Windows supported). Kept GPT4All for fewer moving parts in Python-only setup.
- LangChain: avoided to keep dependencies minimal; custom small utilities instead. 