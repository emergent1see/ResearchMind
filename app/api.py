from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from tempfile import NamedTemporaryFile
from .core import ResearchMind

app = FastAPI(title="ResearchMind API")
engine = ResearchMind()

class Question(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)

@app.get("/health")
def health():
    return {"status": "ok", "chunks": len(engine.chunks)}

@app.post("/documents")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "PDF files only.")
    data = await file.read()
    if len(data) > 20 * 1024 * 1024:
        raise HTTPException(413, "Maximum file size is 20 MB.")
    try:
        with NamedTemporaryFile(suffix=".pdf") as tmp:
            tmp.write(data); tmp.flush()
            count = engine.add_pdf(tmp.name)
    except Exception as exc:
        raise HTTPException(400, f"PDF parsing failed: {exc}") from exc
    return {"filename": file.filename, "chunks_added": count}

@app.post("/ask")
def ask(q: Question):
    return engine.answer(q.question, q.top_k)

@app.post("/search")
def search(q: Question):
    return {"results": engine.search(q.question, q.top_k)}
