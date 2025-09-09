# Simple Local Legal Guide (Indian Constitution) — Requirements

## Goal
Build a completely free, fully local application that answers legal questions and guides users on proper steps using the Indian Constitution as the primary source. No paid APIs; everything runs on the user’s Windows machine (CPU-only).

## In Scope
- Natural language Q&A about rights, duties, and remedies under the Indian Constitution
- Guidance output that is actionable: step-by-step instructions, relevant authorities, and cautions
- Evidence-based responses with citations: Article/Part, page number, and quoted snippets
- Local-first, privacy-preserving retrieval-augmented generation (RAG)
- Support loading a single PDF (the Constitution), with ability to re-index if re-uploaded
- Lightweight UI (single-page) served by the backend
- Session chat history within the browser (no cloud storage)
- Works offline after initial model downloads

## Out of Scope
- Comprehensive coverage of all Indian statutes and case law beyond the Constitution
- Real-time legal updates or legal representation
- Guarantee of correctness; this is a research and guidance tool, not legal advice

## Non-Functional Requirements
- Free and local: no external API calls for inference or embeddings
- CPU-only inference; reasonable performance on typical Windows laptops
- Startup time < 30s after first run (with cached embeddings and models)
- Query response time target: 5–15s on CPU for typical questions
- Privacy: documents and embeddings stored locally
- Robustness: handle malformed PDFs, empty queries, large queries gracefully
- Accessibility: keyboard navigation and readable contrast

## Constraints
- Windows 10/11, Python 3.10+ (recommended 3.11)
- Use open models: sentence-transformers for embeddings, GPT4All-compatible local LLM
- Vector storage in a local embedded DB (Chroma)

## Core Features
1. Document ingestion
   - Load Indian Constitution PDF from local file path or drag-and-drop
   - Extract text, split into chunks, generate embeddings, upsert into vector DB
   - Idempotent re-ingestion: replace or version an existing collection
2. Ask a question / describe a situation
   - Retrieve top-k relevant chunks
   - Construct a grounded prompt for the local LLM
   - Produce: direct answer, legal steps, and cited sources
3. Source transparency
   - Show article/section identifiers, page numbers, and short quotes
   - Click to expand full chunk text
4. Safety & disclaimers
   - Prominent “Not legal advice” banner
   - Encourage consulting a qualified professional for critical matters

## Acceptance Criteria
- Given the Constitution PDF is ingested, when a user asks “What are my rights if detained by police?”, then the app returns:
  - A concise answer with actionable steps (e.g., inform relatives, demand legal counsel, etc.)
  - At least 2 citations to relevant Articles with page numbers
  - A quoted snippet for each citation
- Given no PDF is ingested, when a user queries, then the app prompts to ingest first
- Given a malformed PDF, ingestion reports an understandable error message
- Given a query with no strong matches, the app returns a safe fallback and suggests alternative phrasings

## Success Metrics
- Time-to-first-answer on CPU-only within 15s for typical queries
- User can identify at least one actionable step from answers with clear citations
- Zero external network calls during normal operation (post model download)

## Risks & Mitigations
- Hallucinations: mitigate via citations and grounded prompt
- Performance on low-end CPUs: use small instruct models (e.g., Phi-3-mini) and small embedding model (MiniLM)
- PDF quality issues: add text extraction fallback and clear errors

## Dependencies (planned)
- Backend: FastAPI, Uvicorn
- Vector DB: Chroma
- Embeddings: sentence-transformers `all-MiniLM-L6-v2`
- LLM (local): GPT4All with a small instruct model (e.g., `Phi-3-mini-4k-instruct` GGUF)
- PDF parsing: pypdf
- UI: Static HTML/JS served by FastAPI

## Deliverables
- Working app with ingestion and Q&A
- Documentation covering setup, API, UI, and database
- Default configuration for Windows users 