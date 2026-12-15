import os
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
def env_path(key, default):
    p = Path(os.getenv(key, default))
    return p if p.is_absolute() else ROOT / p
DATABASE_PATH = env_path("DATABASE_PATH", "data/researchmind.db")
DOCUMENTS_DIR = env_path("DOCUMENTS_DIR", "data/documents")
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "").strip() or None
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
