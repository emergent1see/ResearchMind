from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .core import ResearchMind

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "researchmind.db"
MAX_FILE_SIZE = 20 * 1024 * 1024
engine = ResearchMind(str(DB_PATH))


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="ResearchMind", version="1.0.0",
              description="Persistent PDF research assistant using TF-IDF retrieval.",
              lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", **engine.stats()}


@app.get("/documents")
def documents():
    return {"documents": engine.list_documents()}


@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Maximum PDF size is 20 MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The file does not appear to be a valid PDF.")
    temp_path = None
    try:
        with NamedTemporaryFile(suffix=".pdf", delete=False) as temp:
            temp.write(data)
            temp_path = temp.name
        result = engine.add_pdf(temp_path, filename=filename)
        return result
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not process PDF: {exc}") from exc
    finally:
        if temp_path and Path(temp_path).exists():
            Path(temp_path).unlink()


@app.delete("/documents/{document_id}")
def delete_document(document_id: int):
    if not engine.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"deleted": True, "document_id": document_id}


@app.post("/search")
def search(q: Question):
    try:
        return {"question": q.question, "results": engine.search(q.question, q.top_k)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/ask")
def ask(q: Question):
    try:
        return engine.answer(q.question, q.top_k)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
