import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .db import connection

def extract_pages(path):
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")
    pages = [(i, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages, 1)]
    pages = [(i, t) for i, t in pages if t]
    if not pages:
        raise ValueError("No selectable text found. Scanned PDFs require OCR and are not supported yet.")
    return len(reader.pages), pages

def split_text(text, size=1100, overlap=180):
    text = re.sub(r"\\s+", " ", text).strip()
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + size * .6:
                end = boundary
        if text[start:end].strip():
            chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def retrieve(question, top_k=5, document_id=None):
    with connection() as c:
        sql = "SELECT c.document_id,d.filename,c.page_number,c.text FROM chunks c JOIN documents d ON d.id=c.document_id"
        params = ()
        if document_id is not None:
            sql += " WHERE c.document_id=?"
            params = (document_id,)
        rows = c.execute(sql, params).fetchall()
    if not rows:
        return []
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1,2), max_features=50000)
        matrix = vec.fit_transform([r["text"] for r in rows] + [question])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    except ValueError:
        return []
    ranked = sorted(zip(scores, rows), key=lambda x: x[0], reverse=True)
    return [{"document_id": r["document_id"], "filename": r["filename"], "page": r["page_number"], "text": r["text"], "score": round(float(s),4)} for s,r in ranked[:top_k] if s > 0]

def answer_question(question, top_k=5, document_id=None):
    sources = retrieve(question, top_k, document_id)
    if not sources:
        return {"answer":"I couldn't find a relevant passage. Try rephrasing or upload a text-based PDF.", "sources":[], "mode":"retrieval"}
    from .config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
            context = "\\n\\n".join(f"[Source {i+1}: {s['filename']}, page {s['page']}]\\n{s['text']}" for i,s in enumerate(sources))
            result = client.chat.completions.create(model=OPENAI_MODEL, temperature=0.1, messages=[
                {"role":"system","content":"Answer only from supplied excerpts. If the answer is absent, say so. Cite claims as [Source N]. Never invent citations."},
                {"role":"user","content":f"Question: {question}\\n\\nExcerpts:\\n{context}"}])
            return {"answer":result.choices[0].message.content or "No answer returned.", "sources":sources, "mode":"llm"}
        except Exception:
            pass
    return {"answer":"Here are the most relevant passages. Add an API key to .env to enable generated synthesis.\\n\\n"+sources[0]["text"], "sources":sources, "mode":"retrieval"}
