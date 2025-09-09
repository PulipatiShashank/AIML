# UI ↔ API Mapping

## On App Load
- UI: check index status
- API: GET `/api/health`
- Result: toggle UI state `indexPresent`

## Ingestion Flow
- UI: user selects PDF and clicks Ingest
- API: POST `/api/ingest` (multipart) with `file`, `replace=true`
- Result: show pages/chunks count; on success set `indexPresent=true`

## Ask Flow
- UI: user types a question and clicks Ask
- API: POST `/api/query` with `{ query, top_k }`
- Result: render `answer`, `steps`, `citations`; keep `retrieved` for expansion

## Expand Source Chunk
- UI: user clicks a citation to expand
- API: may be inlined in `citations` or fetched via a future endpoint, e.g., GET `/api/source/{chunk_id}`
- Result: display chunk text and metadata

## Error States
- If `/api/health` → `index_present=false`: disable Ask, prompt to ingest
- If `/api/ingest` 4xx/5xx: show error message in IngestPanel
- If `/api/query` 422: highlight missing question

## Telemetry (local only)
- None sent externally; optional console logs for debugging 