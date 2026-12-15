# ResearchMind

A local-first PDF research assistant with a browser interface, persistent document library, passage retrieval, and cited supporting excerpts.

## What users can do

1. Open the app in a browser.
2. Upload a PDF by dragging it onto the upload area or choosing a file.
3. See uploaded papers in **My documents**, including page and indexed-passage counts.
4. Ask questions in **Research chat**.
5. Inspect supporting excerpts with source filename and page number.
6. Delete papers from the library.

## Stack

- FastAPI backend and REST API
- HTML, CSS, and vanilla JavaScript frontend
- SQLite document metadata and passage storage
- pypdf text extraction
- TF-IDF retrieval with scikit-learn
- Optional OpenAI-compatible LLM answer generation

## Windows installation

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked in this terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install and run:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**. API docs: **http://127.0.0.1:8000/docs**.

## macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Optional generated answers

By default, ResearchMind uses TF-IDF to retrieve relevant text and returns the best matching passage. To enable synthesized answers, copy `.env.example` to `.env` and configure your API credentials:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Optionally set `OPENAI_BASE_URL` for an OpenAI-compatible provider. Keep `.env` private and never place the API key in frontend code. Restart the server after changing configuration.

## Storage

Uploaded PDFs are stored in `data/documents/`. SQLite metadata and extracted passages are stored in `data/researchmind.db`. Back up both to preserve your local library.

## API routes

- `GET /api/health`
- `GET /api/documents`
- `POST /api/documents` (multipart form field: `file`)
- `DELETE /api/documents/{document_id}`
- `POST /api/ask` (JSON: `question`, optional `top_k`, optional `document_id`)
- `GET /api/search?q=...&top_k=5`

## Tests

```bash
pytest -q
```

## Limitations and next milestones

This is a complete runnable portfolio MVP, not yet a hardened multi-user production service. Retrieval is lexical TF-IDF, not dense vector search or hybrid RAG. Scanned PDFs without selectable text are rejected; OCR is not included. The optional LLM can still make mistakes, so verify answers against the displayed excerpts. Before public deployment add authentication, per-user access controls, upload malware scanning, rate limiting, background processing, robust observability, and deployment secrets management.

Recommended next upgrades: embeddings + vector database, BM25/dense hybrid retrieval, reranking, OCR, answer evaluation, conversation history, and user authentication.
