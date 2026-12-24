"""Run from the backend folder:  uvicorn app.main:app --reload"""
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.routers import advisor, auth
from app.services.rag_service import warm_up


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the chat search model in the background so the first question is not slow.
    # The server starts right away; only chat waits if it asks before this finishes.
    threading.Thread(target=warm_up, daemon=True).start()
    yield


app = FastAPI(title="Stoxup API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Server-Timing"],
)

app.include_router(auth.router)
app.include_router(advisor.router)


@app.get("/")
def home():
    return {"message": "Stoxup API is running"}
