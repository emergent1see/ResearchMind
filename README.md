# ResearchMind
<<<<<<< HEAD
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
=======
### An Evidence-Grounded AI Research Assistant

> **Project status:** Project specification / initial implementation  
> **Focus:** Advanced RAG · NLP · Information Retrieval · LLM Evaluation

ResearchMind is an AI-powered research assistant designed to help students and researchers explore academic papers, retrieve relevant evidence, and produce answers that are traceable to their original sources.

Unlike a basic PDF chatbot, ResearchMind is designed around **retrieval quality, citation traceability, and measurable answer reliability**. A user can build a collection of papers, ask questions across the collection, inspect the passages used to generate an answer, and compare how different papers approach a research problem.

---

## Contents

- [Problem](#problem)
- [Goals](#goals)
- [Core capabilities](#core-capabilities)
- [System architecture](#system-architecture)
- [Retrieval and answer pipeline](#retrieval-and-answer-pipeline)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [API design](#api-design)
- [Evaluation plan](#evaluation-plan)
- [Reliability and limitations](#reliability-and-limitations)
- [Development roadmap](#development-roadmap)
- [Contribution](#contribution)

## Problem

Academic information is spread across large numbers of papers. Reading and comparing them manually takes time, while ordinary conversational AI systems can produce answers without showing exactly which source supports each claim.

ResearchMind aims to reduce this friction while keeping the researcher in control. It retrieves evidence from a user's own paper collection and makes the supporting passages visible.

## Goals

1. Make a collection of academic PDFs searchable using natural-language questions.
2. Retrieve relevant passages using both lexical and semantic signals.
3. Generate answers grounded in retrieved evidence.
4. Attach source and page references to answer claims where possible.
5. Evaluate retrieval and generation separately.
6. Make the system reproducible, inspectable, and easy to extend.

## Core capabilities

### Document ingestion
- Upload and register academic PDF documents.
- Extract text and retain document metadata.
- Preserve page numbers and source identifiers.
- Detect empty or text-poor PDFs and report extraction problems.

### Hybrid retrieval
- Use **BM25** for exact terms, names, acronyms, and technical phrases.
- Use dense embeddings for semantic similarity.
- Combine rankings using a documented fusion method, such as Reciprocal Rank Fusion.
- Optionally rerank the candidate passages with a cross-encoder.

### Evidence-grounded answers
- Construct prompts from retrieved passages rather than the entire document collection.
- Require the model to distinguish supported information from missing evidence.
- Return source titles, page numbers, and relevant excerpts.
- Provide an explicit “insufficient evidence” response when retrieval does not support an answer.

### Research comparison
- Compare selected papers across dimensions such as objective, method, dataset, evaluation metric, and limitations.
- Present extracted comparisons as a draft for human verification, not as unquestionable facts.

### Evaluation
- Maintain a small, version-controlled question-and-evidence test set.
- Measure retrieval quality and answer quality independently.
- Compare baseline vector retrieval against hybrid retrieval and reranking.

## System architecture

```mermaid
flowchart TD
    A[PDF upload] --> B[Document validation]
    B --> C[Text extraction with page metadata]
    C --> D[Cleaning and chunking]
    D --> E[Embedding generation]
    D --> F[Lexical index: BM25]
    E --> G[Vector index]
    F --> H[Hybrid retrieval]
    G --> H
    H --> I[Optional reranker]
    I --> J[Context and citation builder]
    J --> K[LLM answer generation]
    K --> L[Answer with source references]
    L --> M[User verification]
```

### Main components

| Component | Responsibility |
|---|---|
| Ingestion service | Validates files and coordinates extraction |
| Parser | Extracts text while preserving page metadata |
| Chunker | Creates retrieval-sized passages |
| Embedding service | Converts passages into vectors |
| Search service | Runs lexical and semantic retrieval |
| Reranker | Reorders candidate passages |
| Answer service | Generates evidence-grounded responses |
| Evaluation module | Runs retrieval and answer-quality tests |
| API/UI | Exposes upload, search, and answer workflows |

## Retrieval and answer pipeline

1. **Validate:** Check file type, size, readability, and duplicate uploads.
2. **Extract:** Parse text page by page and retain document and page identifiers.
3. **Normalize:** Remove extraction artefacts without destroying meaningful symbols, equations, or code.
4. **Chunk:** Split text using paragraph-aware boundaries; optionally use overlap to preserve context.
5. **Index:** Store chunk text, metadata, lexical terms, and embeddings.
6. **Retrieve:** Run BM25 and dense retrieval for a user question.
7. **Fuse:** Merge candidate rankings and remove duplicate passages.
8. **Rerank:** Apply a cross-encoder when enabled.
9. **Generate:** Provide the selected passages and strict grounding instructions to the LLM.
10. **Cite:** Return source metadata and excerpts alongside the answer.
11. **Evaluate:** Log retrieval and generation outcomes for offline analysis.

## Technology stack

The stack is intentionally modular; alternatives can be substituted as the project evolves.

| Layer | Suggested technology |
|---|---|
| Language | Python 3.11+ |
| API | FastAPI |
| PDF extraction | PyMuPDF |
| Embeddings | sentence-transformers |
| Lexical search | rank-bm25 or Elasticsearch/OpenSearch |
| Vector search | FAISS for local prototype; Qdrant for service deployment |
| Reranking | sentence-transformers cross-encoder |
| Validation | Pydantic |
| UI | Streamlit initially |
| Testing | pytest |
| Packaging | Docker |

An external or local language model can be connected through a provider adapter. Keep provider-specific code isolated from retrieval logic.

## Project structure

```text
researchmind/
├── app/
│   ├── api/
│   ├── ingestion/
│   ├── parsing/
│   ├── chunking/
│   ├── embeddings/
│   ├── retrieval/
│   ├── reranking/
│   ├── generation/
│   ├── evaluation/
│   └── schemas/
├── data/
│   ├── sample_papers/
│   └── evaluation/
├── frontend/
├── tests/
├── scripts/
├── docs/
├── .env.example
├── requirements.txt
├── Dockerfile
└── README.md
```

## Getting started

> These are the intended setup steps. Update commands and dependencies to match the implementation as it is built.

```bash
git clone https://github.com/<your-username>/researchmind.git
cd researchmind

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Configure the required model provider and storage settings in `.env`, then start the API and interface using the commands documented by the implementation.

## Configuration

Keep secrets out of source control. A future `.env.example` may define:

```env
LLM_PROVIDER=
LLM_MODEL=
LLM_API_KEY=
EMBEDDING_MODEL=
VECTOR_STORE=
DATA_DIRECTORY=./data
TOP_K=8
RERANKING_ENABLED=true
```

Never commit a real API key, private research document, or personal dataset.

## API design

Suggested initial endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/documents` | Upload a paper |
| GET | `/documents` | List indexed papers |
| DELETE | `/documents/{id}` | Remove a paper and its index entries |
| POST | `/search` | Retrieve relevant passages |
| POST | `/ask` | Ask a question over the collection |
| POST | `/compare` | Compare selected papers |
| GET | `/health` | Service health check |

Example question payload:

```json
{
  "question": "How do the selected papers evaluate retrieval quality?",
  "document_ids": ["paper-001", "paper-002"]
}
```

## Evaluation plan

Do not report performance numbers until experiments have actually been run. Build a fixed evaluation set with questions, expected source documents, and relevant page or passage identifiers.

**Retrieval metrics**
- Recall@k: whether relevant evidence appears in the top-k results.
- Precision@k: how many retrieved results are relevant.
- Mean Reciprocal Rank (MRR): how highly the first relevant result is ranked.
- nDCG@k: ranking quality when relevance has graded levels.

**Answer metrics**
- Faithfulness: whether answer claims are supported by retrieved evidence.
- Answer relevance: whether the response addresses the question.
- Citation correctness: whether cited passages actually support the associated claims.
- Abstention quality: whether the system admits when evidence is insufficient.

Compare at least:
1. Dense retrieval baseline.
2. BM25 baseline.
3. Hybrid retrieval.
4. Hybrid retrieval with reranking.

Record dataset version, model name, parameters, and evaluation date for every run.

## Reliability and limitations

- PDF extraction can fail on scanned pages, complex tables, diagrams, and mathematical notation.
- A retrieved passage may be relevant without fully supporting a generated claim.
- Citations are references for verification, not a guarantee of correctness.
- Research comparisons may omit nuance or misinterpret terminology.
- Private papers should not be sent to third-party model providers without permission.
- The system should not invent bibliographic metadata or page references.

## Development roadmap

- [ ] PDF upload and validation
- [ ] Page-aware text extraction
- [ ] Chunking and metadata storage
- [ ] Dense retrieval baseline
- [ ] BM25 retrieval baseline
- [ ] Hybrid retrieval and ranking fusion
- [ ] Reranking option
- [ ] Grounded answer generation
- [ ] Page-level source references
- [ ] Evaluation dataset and metrics
- [ ] Paper comparison workflow
- [ ] Automated tests and Docker setup
- [ ] Demo video and architecture documentation

## Contribution

Contributions are welcome. Open an issue before making a major architectural change. Include tests for new retrieval, parsing, and evaluation behaviour.

## Author

**Your Name**  
AI undergraduate | Interested in NLP, information retrieval, and LLM systems

- GitHub: https://github.com/<your-username>
- LinkedIn: <your-linkedin-url>

---

*ResearchMind is an educational and research-oriented project. Generated answers should be checked against the original papers before being used in academic work.*
>>>>>>> e066a091e1f13d3c50f903a62f338f751de5db2c
