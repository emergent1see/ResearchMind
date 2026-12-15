from pathlib import Path
import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ResearchMind:
    def __init__(self):
        self.chunks = []
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = None

    def add_text(self, document, page, text, size=180, overlap=30):
        words = re.findall(r"\S+", text)
        start = 0
        while start < len(words):
            end = min(start + size, len(words))
            self.chunks.append({"document": document, "page": page,
                                "text": " ".join(words[start:end])})
            if end == len(words): break
            start = max(start + 1, end - overlap)
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])

    def add_pdf(self, path):
        reader = PdfReader(str(path))
        before = len(self.chunks)
        for page, item in enumerate(reader.pages, 1):
            self.add_text(Path(path).name, page, item.extract_text() or "")
        return len(self.chunks) - before

    def search(self, question, top_k=5):
        if self.matrix is None: return []
        scores = cosine_similarity(self.vectorizer.transform([question]), self.matrix).ravel()
        ids = scores.argsort()[::-1][:top_k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in ids if scores[i] > 0]

    def answer(self, question, top_k=5):
        hits = self.search(question, top_k)
        if not hits:
            return {"answer": "No relevant evidence was found in the indexed documents.",
                    "citations": [], "evidence": []}
        return {"answer": "Relevant retrieved passages:\n\n" + "\n\n".join(
                    "- " + h["text"][:600] for h in hits[:3]),
                "citations": [{"document": h["document"], "page": h["page"],
                               "score": round(h["score"], 4)} for h in hits],
                "evidence": hits}

def load_folder(engine, folder):
    total = 0
    for pdf in Path(folder).glob("*.pdf"):
        total += engine.add_pdf(pdf)
    return total
