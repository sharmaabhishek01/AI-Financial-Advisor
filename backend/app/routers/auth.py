import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import LoginRequest, RegisterRequest
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(tags=["auth"])


@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    t0 = time.perf_counter()
    existing = db.query(User).filter(or_(User.username == data.username, User.email == data.email)).first()
    t1 = time.perf_counter()
    print(f"[register] database connect + lookup {t1 - t0:.2f}s")
    if existing:
        raise HTTPException(409, "That username or email is already registered.")

    hashed = hash_password(data.password)
    t2 = time.perf_counter()
    db.add(User(username=data.username, email=data.email, password=hashed))
    db.commit()
    t3 = time.perf_counter()
    print(f"[register] password hash {t2 - t1:.2f}s | save {t3 - t2:.2f}s")
    return {"message": "Account created. You can log in now."}


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(401, "Invalid username or password.")
    return {"access_token": create_access_token(user.username), "token_type": "bearer"}
