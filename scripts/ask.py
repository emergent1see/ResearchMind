import argparse
from app.core import ResearchMind, load_folder
p = argparse.ArgumentParser()
p.add_argument("--pdf-dir", default="data/papers")
p.add_argument("--question", required=True)
a = p.parse_args()
engine = ResearchMind()
print("Indexed chunks:", load_folder(engine, a.pdf_dir))
result = engine.answer(a.question)
print(result["answer"])
for c in result["citations"]:
    print(f"Source: {c['document']} page {c['page']} score={c['score']}")
