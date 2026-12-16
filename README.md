# ResearchMind

A local-first PDF research workspace. Upload PDFs through a browser, keep an indexed library between restarts, search passages, ask questions, and inspect page-level source references.

## What is included

- Browser interface for PDF upload, library listing, deletion, and question answering.
- FastAPI REST API with OpenAPI docs.
- SQLite persistence for document metadata and extracted passages.
- PDF text extraction with page numbers using `pypdf`.
- Overlapping text chunking and TF-IDF retrieval.
- CLI for ingestion and interactive questions.
- Basic automated tests.

## Important technical scope

This version is a complete working retrieval application, but it is **not yet a generative LLM RAG system**. It uses TF-IDF to find relevant passages and returns the best matching passage with source references. It does not synthesize an answer with an LLM. Scanned/image-only PDFs need OCR, which is not included. PDF files are stored as extracted text and metadata in SQLite; original PDF bytes are not retained. The application has no authentication, so run it on localhost or behind an appropriately secured deployment. Do not expose it publicly as-is.

## Windows setup (PowerShell)

Open PowerShell in the `ResearchMind` project folder.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.api:app --reload
```

If PowerShell blocks activation, run this once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open:

- Web application: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## How a user uploads a document

1. Open http://127.0.0.1:8000.
2. Click **Choose a PDF to upload**.
3. Select a text-based PDF (maximum 20 MB).
4. Click **Upload and index PDF**.
5. The server extracts text page by page, splits it into overlapping passages, and saves the passages in `data/researchmind.db`.
6. The uploaded document appears in the library.
7. Enter a question and click **Find answers**. ResearchMind returns the highest-ranked passage and source pages.

The browser sends the PDF as multipart form data to `POST /documents`. You can also use `/docs` to test the endpoint manually.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Browser application |
| GET | `/health` | Health and document/chunk counts |
| GET | `/documents` | List indexed documents |
| POST | `/documents` | Upload and index a PDF |
| DELETE | `/documents/{document_id}` | Delete a document and its passages |
| POST | `/search` | Retrieve relevant passages |
| POST | `/ask` | Return best passage and source references |

Example request for `/ask`:

```json
{
  "question": "What problem does the paper address?",
  "top_k": 5
}
```

## CLI

In a second terminal from the project root:

```powershell
python scripts/ask.py --pdf "C:\path\to\paper.pdf"
python scripts/ask.py --question "What is the proposed method?"
python scripts/ask.py
```

The CLI and API use the same SQLite database by default.

## Run tests

```powershell
pytest -q
```

## Project structure

```text
ResearchMind/
├── app/
│   ├── __init__.py
│   ├── api.py
│   └── core.py
├── data/
│   └── papers/
│       └── ADD_PDFS_HERE.md
├── scripts/
│   └── ask.py
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   └── test_core.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Next engineering upgrades

For a stronger research-grade RAG system, add hybrid BM25 + dense retrieval, reranking, an LLM answer-generation layer with strict source grounding, OCR for scanned PDFs, document-level access controls, background ingestion jobs, and a proper evaluation dataset (Recall@k, MRR, faithfulness, and citation accuracy).

### See deployement here
[live 🔗 research-mind](https://research-mind-aktol1zu2-emergent9.vercel.app)

## Screenshot

![alt text](image.png)