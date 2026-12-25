"""Central settings. Values come from the .env file in the project root."""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent

load_dotenv(PROJECT_DIR / ".env")
load_dotenv(PROJECT_DIR / ".env.local")
load_dotenv(BACKEND_DIR / ".env")

DOCUMENTS_DIR = BACKEND_DIR / "documents"
VECTORSTORE_DIR = Path(os.getenv("VECTORSTORE_DIR", BACKEND_DIR / "vectorstore"))
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to {PROJECT_DIR / '.env'} (see .env.example).")
    return value


# Some hosts give "postgres://", which SQLAlchemy no longer accepts
DATABASE_URL = require("DATABASE_URL").replace("postgres://", "postgresql://", 1)
SECRET_KEY = require("SECRET_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]


@lru_cache
def get_llm():
    from langchain_groq import ChatGroq

    # "low" reasoning makes the gpt-oss models answer noticeably sooner
    options = {"reasoning_effort": "low"} if "gpt-oss" in GROQ_MODEL else {}
    return ChatGroq(
        groq_api_key=require("GROQ_API_KEY"),
        model_name=GROQ_MODEL,
        timeout=30,
        max_retries=1,
        **options,
    )
