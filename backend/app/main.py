
"""Run from the backend folder: uvicorn app.main:app --reload"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.database import Base, engine
from app.models import User
from app.routers import advisor, auth

app = FastAPI(title="Stoxup API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create missing database tables on application startup.
@app.on_event("startup")
def create_database_tables():
    Base.metadata.create_all(bind=engine)


app.include_router(auth.router)
app.include_router(advisor.router)


@app.get("/")
def home():
    return {"message": "Stoxup API is running"}
