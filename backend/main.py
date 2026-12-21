"""Keeps the old command `uvicorn main:app --reload` working. The app lives in app/main.py."""
from app.main import app  # noqa: F401
