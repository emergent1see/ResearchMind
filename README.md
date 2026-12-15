# ResearchMind
**A local research assistant for searchable academic PDFs**

ResearchMind extracts PDF text page by page, splits it into overlapping passages, indexes passages with TF-IDF, and retrieves relevant evidence with document/page references. This initial implementation is an extractive retrieval system, not a generative LLM chatbot.

## Features
- PDF ingestion with page metadata
- Overlapping passage chunking
- Local TF-IDF retrieval
- Ranked evidence and source references
- Abstention when no relevant passage is found
- FastAPI upload, search, and ask endpoints

## Architecture
```mermaid
flowchart TD
 A[PDF] --> B[Page text extraction]
 B --> C[Chunking with metadata]
 C --> D[TF-IDF index]
 E[Question] --> F[Query vectorization]
 D --> G[Similarity ranking]
 F --> G
 G --> H[Evidence passages]
 H --> I[Answer and page citations]
```

## Run locally
Python 3.10+ recommended.
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```
Put permitted PDFs in `data/papers/` and run:
```bash
python scripts/ask.py --pdf-dir data/papers --question "What methods are used?"
```
API:
```bash
uvicorn app.api:app --reload
```
Open `http://127.0.0.1:8000/docs`.

## API
- `GET /health`
- `POST /documents` multipart PDF upload
- `POST /ask` and `POST /search`: `{"question":"retrieval methods","top_k":5}`

## Evaluation
Create labelled questions and relevant document/page pairs. Measure Recall@k, Precision@k, MRR, and citation correctness. Compare TF-IDF against BM25, dense retrieval, hybrid retrieval, and reranking before publishing performance claims.

## Limitations and roadmap
Scanned PDFs require OCR. TF-IDF is lexical and can miss semantic matches. Page citations identify retrieved passages but do not guarantee that an answer is correct. Next steps: BM25 + dense retrieval, reranking, OCR, persistent indexes, LLM generation with grounded citations, and a repeatable evaluation set.

## Privacy
Only process documents you are authorized to use. Do not commit private papers or API keys.

## Author
Your Name | GitHub: https://github.com/<your-username> | LinkedIn: <your-linkedin-url>
