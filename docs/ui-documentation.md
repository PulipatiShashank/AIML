# UI Routes and Components

## Routes
- `/` (Single Page)
  - Header with app title and disclaimer
  - Tabs/sections for Ingest and Ask

## Components
1. Header
   - Title: “Legal Guide (Constitution of India)”
   - Disclaimer banner: “Educational tool, not legal advice.”
2. IngestPanel
   - File picker (drag-and-drop or browse) for PDF
   - Button: “Ingest PDF” → calls `/api/ingest`
   - Status area: progress, success/error
3. AskPanel
   - Textarea for question/situation
   - Button: “Ask” → calls `/api/query`
   - Settings: `top_k` (default 5)
4. AnswerView
   - Answer summary (short paragraph)
   - Steps list (numbered)
   - Citations list: Article/Part, page number, short quote
   - “Expand source” to view chunk text
5. History
   - Local-only list of previous questions/answers in the session
   - Click to re-open

## UI State
- `ingestStatus`: idle | running | success | error (with message)
- `indexPresent`: boolean (checked via `/api/health`)
- `question`: string
- `answers`: array of { id, text, steps[], citations[] }
- `history`: array of { question, timestamp }

## Interactions
- On load: ping `/api/health` to show index status
- Ingest flow: select PDF → click Ingest → show progress and final status
- Ask flow: type question → click Ask → render streaming/complete answer

## Accessibility
- Keyboard focus order for inputs and buttons
- Sufficient contrast, readable font sizes

## Visual Notes (wireframe level)
- Two-column layout on desktop: left (Ingest/Ask), right (Answer/History)
- Single-column on mobile 