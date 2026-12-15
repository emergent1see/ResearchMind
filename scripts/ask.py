import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import ResearchMind


def main():
    parser = argparse.ArgumentParser(description="Ingest a PDF and ask questions from your local library.")
    parser.add_argument("--pdf", help="Optional path to a PDF to ingest.")
    parser.add_argument("--question", help="Question to ask. Omit for interactive mode.")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--db", default=str(ROOT / "data" / "researchmind.db"))
    args = parser.parse_args()

    if not 1 <= args.top_k <= 20:
        parser.error("--top-k must be between 1 and 20.")

    engine = ResearchMind(args.db)
    if args.pdf:
        result = engine.add_pdf(args.pdf)
        print("Ingestion result:")
        print(json.dumps(result, indent=2))

    if args.question:
        print(json.dumps(engine.answer(args.question, args.top_k), indent=2, ensure_ascii=False))
        return

    print("\nResearchMind CLI. Type 'exit' to quit.")
    print(f"Library: {args.db}")
    while True:
        question = input("\nQuestion: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if len(question) < 3:
            print("Enter at least 3 characters.")
            continue
        print(json.dumps(engine.answer(question, args.top_k), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
