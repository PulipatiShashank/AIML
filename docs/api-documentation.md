# API Documentation

Base URL: `http://localhost:8000`

## Health
GET `/api/health`
- 200 OK
```json
{
  "status": "ok",
  "index_present": true
}
```

## Ingest PDF
POST `/api/ingest` (multipart/form-data)
- Form fields:
  - `file`: PDF file (required)
  - `replace`: boolean (optional, default true) — replace existing index
- Responses:
  - 200 OK
```json
{
  "message": "ingested",
  "num_pages": 410,
  "num_chunks": 3200
}
```
  - 400 Bad Request (e.g., invalid file)
```json
{ "error": "Unsupported file type" }
```

## Query
POST `/api/query`
- Content-Type: `application/json`
- Body:
```json
{
  "query": "What are my rights if detained by police?",
  "top_k": 5
}
```
- 200 OK
```json
{
  "answer": "You have the right to...",
  "steps": [
    "Inform a relative or friend",
    "Request legal counsel",
    "Ask for grounds of arrest"
  ],
  "citations": [
    {
      "article": "Article 22",
      "page": 145,
      "quote": "No person who is arrested shall...",
      "chunk_id": "c_00123"
    }
  ],
  "retrieved": [
    {
      "chunk_id": "c_00123",
      "score": 0.82
    }
  ]
}
```
- 422 Unprocessable Entity (missing fields)

## Models
- HealthResponse
  - `status`: string
  - `index_present`: boolean
- IngestResponse
  - `message`: string
  - `num_pages`: integer
  - `num_chunks`: integer
- QueryRequest
  - `query`: string
  - `top_k`: integer (default 5, 1–20)
- QueryResponse
  - `answer`: string
  - `steps`: string[]
  - `citations`: array of { `article`: string | null, `page`: integer | null, `quote`: string, `chunk_id`: string }
  - `retrieved`: array of { `chunk_id`: string, `score`: number }

## Errors
- `400`: invalid file, ingestion failure
- `404`: index not found (should be rare; normally `index_present=false` in health)
- `422`: validation errors
- `500`: unexpected server error

## Notes
- All operations are local; internet is only needed for first-time model download
- Chroma persist directory is local; ingestion replaces the `constitution` collection by default 