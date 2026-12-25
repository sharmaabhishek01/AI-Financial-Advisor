"""Run from the backend folder:  uvicorn app.main:app --reload"""
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.config import CORS_ORIGINS
from app.database import Base, engine
from app.models import User  # noqa: F401  (registers the table)
from app.routers import advisor, auth
from app.services.rag_service import warm_up


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Check the database at startup and create any missing tables
    try:
        Base.metadata.create_all(bind=engine)
        print("[startup] database OK")
    except SQLAlchemyError as e:
        print("[startup] DATABASE NOT AVAILABLE:", e)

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


# Without this, a database error reaches the browser with no CORS headers and the
# page wrongly says "Can't reach the server"
@app.exception_handler(SQLAlchemyError)
def database_error(request: Request, exc: SQLAlchemyError):
    print("Database error:", exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "Database error. Check that PostgreSQL is running, then see the backend terminal."},
    )


app.include_router(auth.router)
app.include_router(advisor.router)


@app.get("/")
def home():
    return {"message": "Stoxup API is running"}
