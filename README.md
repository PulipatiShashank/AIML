# Legal Guide (Constitution of India) — Local, Free

A simple local app that answers questions using the Indian Constitution via retrieval-augmented generation (RAG). No paid services. Runs on CPU.

## Requirements
- Windows 10/11
- Python 3.11 (3.10–3.12 should work)

## Setup
1. Open PowerShell in the project root (`AIML`)
2. Create and activate a virtual environment:
```
python -m venv .venv
.\.venv\Scripts\activate
```
3. Install dependencies:
```
pip install -r requirements.txt
```

## Run (Development)
1. Start the API/UI with auto-reload:
```
uvicorn app.main:app --reload
```
2. Open your browser at `http://localhost:8000`

## Run (Production)
- Recommended command:
```
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```
- Optionally place a reverse proxy (IIS/NGINX) in front for TLS.

## Configuration (Environment Variables)
You can create a `.env` file in the project root to override defaults:

- `APP_NAME` — default: "Legal Guide (Constitution of India)"
- `HOST` — default: `0.0.0.0`
- `PORT` — default: `8000`
- `RELOAD` — default: `false`
- `CORS_ORIGINS` — comma-separated origins, default: `http://localhost,http://localhost:8000`
- `MAX_UPLOAD_MB` — default: `25`
- `DATA_DIR` — default: `data`
- `CHROMA_SUBDIR` — default: `chroma`
- `MODELS_SUBDIR` — default: `models`
- `LOCAL_MODEL_FILENAME` — default: `Phi-3-mini-4k-instruct.Q4_0.gguf`
- `MODEL_MAX_TOKENS` — default: `700`
- `MODEL_TEMPERATURE` — default: `0.1`
- `MODEL_THREADS` — default: `4`

Example `.env`:
```
PORT=8080
CORS_ORIGINS=http://localhost,http://127.0.0.1:8080
MAX_UPLOAD_MB=50
LOCAL_MODEL_FILENAME=Phi-3-mini-4k-instruct.Q4_0.gguf
```

## Usage
- Ingest: Choose the Indian Constitution PDF and click Ingest
- Ask: Type your question/situation and click Ask

## Notes
- First run downloads a free local LLM model (GPT4All). Keep internet on once; afterwards it runs offline.
- Data is stored locally under `data/`.

## Windows Service (optional)
To run on boot as a background service, consider `nssm` or `pm2` (with Python script) to wrap the uvicorn command.

## Troubleshooting
- If ingestion is slow: be patient, embeddings on CPU can take a few minutes.
- If model download fails: retry; ensure disk space under `data/models`.

## Disclaimer
This is an educational tool and not legal advice. 