from fastapi import FastAPI
from pydantic import BaseModel

from rag_service import ask_financial_advisor
from stock_service import get_stock_info, analyze_stock
from fastapi.middleware.cors import CORSMiddleware
from stock_prediction import predict_stock_price

from typing import Dict
from news_service import summarize_news

from sqlalchemy.orm import Session
from fastapi import Depends

from models import User
from schemas import RegisterRequest
from db_dependency import get_db
from security import hash_password

from portfolio_service import (
    analyze_portfolio,
    portfolio_ai_review
)

from schemas import LoginRequest
from security import (
    verify_password,
    create_access_token
)

class PortfolioRequest(BaseModel):
    holdings: Dict[str, float]

app = FastAPI()

class ChatRequest(BaseModel):
    question: str


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "AI Financial Advisor"
    }

@app.post("/chat")
def chat(data: ChatRequest):

    answer = ask_financial_advisor(
        data.question
    )

    return {
        "answer": answer
    }

@app.get("/stock/{symbol}")
def stock_analysis(symbol: str):

    data = get_stock_info(symbol)

    return data

@app.get("/stock-analysis/{symbol}")
def stock_ai_analysis(symbol: str):

    return {
        "analysis": analyze_stock(symbol)
    }


@app.post("/portfolio-analysis")
def portfolio_analysis(data: PortfolioRequest):

    portfolio_data = analyze_portfolio(
        data.holdings
    )

    review = portfolio_ai_review(
        portfolio_data
    )

    return {
        "portfolio": portfolio_data,
        "ai_review": review
    }

@app.get("/financial-news")
def financial_news():

    return {
        "summary": summarize_news()
    }

@app.get("/predict-stock/{symbol}")
def predict_stock(symbol: str):

    return predict_stock_price(symbol)

@app.post("/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.username == data.username
    ).first()

    if existing_user:

        return {
            "message": "Username already exists"
        }

    new_user = User(
        username=data.username,
        email=data.email,
        password=hash_password(
            data.password
        )
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)

    return {
        "message": "User Registered Successfully"
    }


@app.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.username == data.username
    ).first()

    if not user:
        return {
            "message": "Invalid Username"
        }

    if not verify_password(
        data.password,
        user.password
    ):
        return {
            "message": "Invalid Password"
        }

    token = create_access_token(
        {
            "sub": user.username
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }