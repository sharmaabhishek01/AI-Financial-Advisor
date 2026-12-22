"""Run from the backend folder:  uvicorn app.main:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.routers import advisor, auth

app = FastAPI(title="AI Finance Advisor API", version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router)
app.include_router(advisor.router)


@app.get("/")
def home():
    return {"message": "AI Finance Advisor API is running"}
