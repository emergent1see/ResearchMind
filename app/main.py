import uuid
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .config import DOCUMENTS_DIR, MAX_UPLOAD_MB
from .db import init_db, connection
from .engine import extract_pages, split_text, answer_question, retrieve

app = FastAPI(title="ResearchMind", version="1.0.0")
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
init_db()

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)
    document_id: int | None = None

@app.get("/api/health")
def health():
    with connection() as c:
        return {"status":"ok", "documents":c.execute("SELECT COUNT(*) FROM documents").fetchone()[0]}

@app.get("/api/documents")
def list_documents():
    with connection() as c:
        return [dict(r) for r in c.execute("SELECT id,filename,page_count,chunk_count,uploaded_at FROM documents ORDER BY id DESC")]

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "paper.pdf").name
    if Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Only PDF files are supported.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "The file is empty.")
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Maximum upload size is {MAX_UPLOAD_MB} MB.")
    stored = uuid.uuid4().hex + ".pdf"
    target = DOCUMENTS_DIR / stored
    target.write_bytes(data)
    try:
        pages_count, pages = extract_pages(target)
        chunks = [(page, chunk) for page, text in pages for chunk in split_text(text)]
        if not chunks:
            raise ValueError("No text could be extracted from this PDF.")
        with connection() as c:
            cur = c.execute("INSERT INTO documents(filename,stored_name,page_count,chunk_count) VALUES(?,?,?,?)", (filename,stored,pages_count,len(chunks)))
            doc_id = cur.lastrowid
            c.executemany("INSERT INTO chunks(document_id,page_number,text) VALUES(?,?,?)", [(doc_id,p,t) for p,t in chunks])
        return {"id":doc_id,"filename":filename,"page_count":pages_count,"chunk_count":len(chunks),"status":"processed"}
    except ValueError as e:
        target.unlink(missing_ok=True)
        raise HTTPException(422, str(e)) from e
    except Exception as e:
        target.unlink(missing_ok=True)
        raise HTTPException(400, f"PDF processing failed: {e}") from e

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int):
    with connection() as c:
        row = c.execute("SELECT stored_name FROM documents WHERE id=?", (document_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Document not found.")
        c.execute("DELETE FROM documents WHERE id=?", (document_id,))
    (DOCUMENTS_DIR / row["stored_name"]).unlink(missing_ok=True)
    return {"status":"deleted"}

@app.post("/api/ask")
def ask(req: AskRequest):
    return answer_question(req.question, req.top_k, req.document_id)

@app.get("/api/search")
def search(q: str = Query(min_length=2), top_k: int = Query(default=5,ge=1,le=10), document_id: int | None = None):
    return {"results":retrieve(q,top_k,document_id)}

app.mount("/", StaticFiles(directory=Path(__file__).parent/"static", html=True), name="frontend")
