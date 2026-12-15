import hashlib
import re
import sqlite3
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ResearchMind:
    """Persistent PDF ingestion and TF-IDF passage retrieval backed by SQLite."""

    def __init__(self, db_path: str = "data/researchmind.db", chunk_size: int = 900, overlap: int = 150):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.chunk_size = chunk_size
        self.overlap = overlap
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    sha256 TEXT NOT NULL UNIQUE,
                    page_count INTEGER NOT NULL,
                    chunk_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    page_number INTEGER NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL
                )
            """)
            conn.execute("PRAGMA foreign_keys = ON")

    @staticmethod
    def _extract_pages(pdf_path: str) -> list[str]:
        reader = PdfReader(pdf_path)
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ValueError("The PDF is password-protected.") from exc
        pages = []
        for page in reader.pages:
            pages.append((page.extract_text() or "").strip())
        if not any(pages):
            raise ValueError("No extractable text found. This may be a scanned PDF; OCR is not included.")
        return pages

    def _split_text(self, text: str) -> list[str]:
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return []
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            if end == len(text):
                break
            start = max(end - self.overlap, start + 1)
        return chunks

    def add_pdf(self, pdf_path: str, filename: str | None = None) -> dict[str, Any]:
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path}")
        raw = path.read_bytes()
        if not raw.startswith(b"%PDF"):
            raise ValueError("The uploaded file is not a valid PDF.")
        digest = hashlib.sha256(raw).hexdigest()
        display_name = filename or path.name
        pages = self._extract_pages(str(path))
        prepared = []
        for page_number, page_text in enumerate(pages, start=1):
            for index, chunk in enumerate(self._split_text(page_text), start=1):
                prepared.append((page_number, index, chunk))
        if not prepared:
            raise ValueError("The PDF contains no usable text.")

        with self._connect() as conn:
            existing = conn.execute("SELECT id, filename, chunk_count FROM documents WHERE sha256=?", (digest,)).fetchone()
            if existing:
                return {"document_id": existing["id"], "filename": existing["filename"],
                        "page_count": len(pages), "chunks_added": 0, "duplicate": True}
            cursor = conn.execute(
                "INSERT INTO documents(filename, sha256, page_count, chunk_count) VALUES(?,?,?,?)",
                (display_name, digest, len(pages), len(prepared))
            )
            document_id = cursor.lastrowid
            conn.executemany(
                "INSERT INTO chunks(document_id, page_number, chunk_index, content) VALUES(?,?,?,?)",
                [(document_id, page, index, content) for page, index, content in prepared]
            )
        return {"document_id": document_id, "filename": display_name, "page_count": len(pages),
                "chunks_added": len(prepared), "duplicate": False}

    def list_documents(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT d.id, d.filename, d.page_count, d.chunk_count, d.created_at,
                       COALESCE(SUM(LENGTH(c.content)), 0) AS extracted_characters
                FROM documents d LEFT JOIN chunks c ON c.document_id=d.id
                GROUP BY d.id ORDER BY d.created_at DESC, d.id DESC
            """).fetchall()
        return [dict(row) for row in rows]

    def delete_document(self, document_id: int) -> bool:
        with self._connect() as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cursor = conn.execute("DELETE FROM documents WHERE id=?", (document_id,))
            return cursor.rowcount > 0

    def _all_chunks(self):
        with self._connect() as conn:
            return conn.execute("""
                SELECT c.id, c.document_id, c.page_number, c.chunk_index, c.content, d.filename
                FROM chunks c JOIN documents d ON d.id=c.document_id
                ORDER BY c.id
            """).fetchall()

    def search(self, question: str, top_k: int = 5) -> list[dict[str, Any]]:
        question = question.strip()
        if len(question) < 3:
            raise ValueError("Question must contain at least 3 characters.")
        rows = self._all_chunks()
        if not rows:
            return []
        texts = [row["content"] for row in rows]
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        try:
            matrix = vectorizer.fit_transform(texts + [question])
        except ValueError:
            return []
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
        ranked = scores.argsort()[::-1][:max(1, min(int(top_k), 20))]
        results = []
        for index in ranked:
            score = float(scores[index])
            if score <= 0:
                continue
            row = rows[int(index)]
            results.append({
                "document_id": row["document_id"],
                "filename": row["filename"],
                "page": row["page_number"],
                "chunk_id": row["id"],
                "score": round(score, 4),
                "text": row["content"]
            })
        return results

    def answer(self, question: str, top_k: int = 5) -> dict[str, Any]:
        results = self.search(question, top_k)
        if not results:
            return {
                "question": question,
                "answer": "I could not find a relevant passage in the uploaded documents.",
                "sources": [],
                "method": "TF-IDF retrieval; no generative LLM is configured."
            }
        # Deliberately extractive: do not fabricate a generated answer.
        best = results[0]
        return {
            "question": question,
            "answer": best["text"],
            "note": "This is the highest-ranked source passage, not an LLM-generated synthesis.",
            "sources": [
                {"filename": item["filename"], "document_id": item["document_id"],
                 "page": item["page"], "score": item["score"], "chunk_id": item["chunk_id"]}
                for item in results
            ],
            "method": "TF-IDF retrieval with extractive passage return."
        }

    def stats(self) -> dict[str, int]:
        with self._connect() as conn:
            docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        return {"documents": docs, "chunks": chunks}
