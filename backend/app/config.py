"""Central settings. Values come from the .env file in the project root."""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent

load_dotenv(PROJECT_DIR / ".env")
load_dotenv(PROJECT_DIR / ".env.local")

DOCUMENTS_DIR = BACKEND_DIR / "documents"
VECTORSTORE_DIR = PROJECT_DIR / "vectorstore"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to {PROJECT_DIR / '.env'} (see .env.example).")
    return value


DATABASE_URL = require("DATABASE_URL")
SECRET_KEY = require("SECRET_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")


@lru_cache
def get_llm():
    from langchain_groq import ChatGroq

    return ChatGroq(groq_api_key=require("GROQ_API_KEY"), model_name="openai/gpt-oss-20b")
