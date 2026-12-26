import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "SmartLogi")
DATABASE_URL = os.getenv("DATABASE_URL")
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads/preuves"))
MAX_PROOF_SIZE = 5 * 1024 * 1024

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

if not JWT_SECRET_KEY or not JWT_SECRET_KEY.strip():
    raise RuntimeError("JWT_SECRET_KEY is required")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
GROQ_TIMEOUT_SECONDS = float(os.getenv("GROQ_TIMEOUT_SECONDS", "15"))
