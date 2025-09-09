# Database Details (Vector Store)

## Engine
- Chroma (embedded, local persistence)
- Persistence path: `./data/chroma`

## Collection
- Name: `constitution`
- Embedding dimension: 384 (for `all-MiniLM-L6-v2`)

## Document/Chunk Schema (conceptual)
- `id`: string (UUID)
- `text`: string (chunk content)
- `embedding`: float[384] (managed by Chroma)
- `metadata`:
  - `source`: string (e.g., `constitution.pdf`)
  - `page`: integer (1-based)
  - `chunk_index`: integer (0-based within page or document)
  - `article`: string | null (best-effort extraction via regex)
  - `created_at`: ISO datetime

## Indexing Parameters
- `chunk_size`: ~1000 characters
- `chunk_overlap`: ~200 characters
- `top_k`: 5 by default per query

## Operations
- Ingest (replace): drop and recreate `constitution` collection when `replace=true`
- Upsert: add new chunks with metadata
- Query: cosine similarity search returning top_k with scores

## Storage
- PDF files stored at `./data/source_pdfs`
- Model weights cached under GPT4All default path (configurable)

## Maintenance
- Re-ingest on new PDF version
- Vacuum/cleanup: remove orphaned collections if needed

## Notes
- All data stays local; no network calls during retrieval/query
- Backups: optional zip of `./data/chroma` and `./data/source_pdfs` 