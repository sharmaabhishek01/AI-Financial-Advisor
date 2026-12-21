"""Run from the backend folder:  python -m scripts.create_tables"""
from app.database import Base, engine
from app.models import User  # noqa: F401  (registers the table)

Base.metadata.create_all(bind=engine)
print("Tables created successfully")
