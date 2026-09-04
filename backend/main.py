
from fastapi import FastAPI
from pydantic import BaseModel

from fastapi.middleware.cors import CORSMiddleware

from typing import Dict
import yfinance as yf
import re
from stock_service import get_current_stock_price

from rag_service import ask_financial_advisor
from stock_service import get_stock_info, analyze_stock, get_ticker
from stock_prediction import predict_stock_price
from news_service import summarize_news

from sqlalchemy.orm import Session
from fastapi import Depends

from models import User
from schemas import RegisterRequest, LoginRequest
from db_dependency import get_db

from security import (
    hash_password,
    verify_password,
    create_access_token
)

from portfolio_service import (
    analyze_portfolio,
    portfolio_ai_review
)


app = FastAPI(
    title="AI Financial Advisor",
    description="AI-powered financial advisor with stock analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class PortfolioRequest(BaseModel):
    holdings: Dict[str, float]



@app.get("/")
def home():

    return {
        "message": "AI Financial Advisor API is running"
    }


def is_stock_price_question(question: str) -> bool:

    question = question.lower().strip()

    stock_keywords = [
        "stock price",
        "share price",
        "current price",
        "today's price",
        "today price",
        "today's stock",
        "today stock",
        "latest price",
        "latest stock price",
        "market price",
        "stock value",
        "share value",
        "how much is",
        "price of",
        "price for"
    ]

    return any(
        keyword in question
        for keyword in stock_keywords
    )


def extract_company_name(question: str):

    question = question.strip()

    patterns = [

        r"price of (.+?)(?:\?|$)",

        r"price for (.+?)(?:\?|$)",

        r"stock price of (.+?)(?:\?|$)",

        r"share price of (.+?)(?:\?|$)",

        r"current price of (.+?)(?:\?|$)",

        r"latest price of (.+?)(?:\?|$)",

        r"today'?s price of (.+?)(?:\?|$)",

        r"today'?s stock price of (.+?)(?:\?|$)",

        r"current stock price of (.+?)(?:\?|$)",

        r"stock price for (.+?)(?:\?|$)",

        r"share price for (.+?)(?:\?|$)"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            question,
            re.IGNORECASE
        )

        if match:

            company = match.group(1).strip()

            # Remove common unnecessary words
            company = re.sub(
                r"\b(stock|share|company)\b",
                "",
                company,
                flags=re.IGNORECASE
            )

            return company.strip()

    return None


def get_current_stock_price(company_name):

    try:


        ticker_symbol = get_ticker(company_name)

        if not ticker_symbol:

            # Maybe user directly entered ticker
            ticker_symbol = company_name.upper().strip()

        print(
            "Searching stock:",
            company_name
        )

        print(
            "Resolved ticker:",
            ticker_symbol
        )

        stock = yf.Ticker(
            ticker_symbol
        )



        current_price = None

        try:

            current_price = (
                stock.fast_info.get(
                    "last_price"
                )
            )

        except Exception:

            current_price = None


        if current_price is None:

            history = stock.history(
                period="5d"
            )

            if history.empty:

                return {
                    "error":
                    "No stock data found."
                }

            current_price = float(
                history["Close"].iloc[-1]
            )


        try:

            info = stock.info

        except Exception:

            info = {}


        company = info.get(
            "longName",
            company_name.title()
        )

        currency = info.get(
            "currency",
            "USD"
        )

        exchange = info.get(
            "exchange",
            ""
        )


        return {

            "symbol": ticker_symbol,

            "company": company,

            "price": round(
                float(current_price),
                2
            ),

            "currency": currency,

            "exchange": exchange

        }


    except Exception as e:

        print(
            "Stock price error:",
            str(e)
        )

        return {
            "error":
            "Unable to find stock information."
        }


def create_stock_price_response(stock_data):

    if "error" in stock_data:

        return (
            "I couldn't find reliable market data for "
            "that company or stock symbol. Please check "
            "the company name or ticker symbol and try again."
        )


    currency = stock_data["currency"]

    price = stock_data["price"]

    company = stock_data["company"]

    symbol = stock_data["symbol"]

    exchange = stock_data["exchange"]


    # Currency symbol
    if currency == "INR":
        currency_symbol = "₹"

    elif currency == "USD":
        currency_symbol = "$"

    elif currency == "GBP":
        currency_symbol = "£"

    elif currency == "EUR":
        currency_symbol = "€"

    else:
        currency_symbol = currency + " "


    exchange_text = ""

    if exchange:

        exchange_text = (
            f" on {exchange}"
        )


    response = f"""
### 📊 {company} — Stock Price

**Ticker:** `{symbol}`

**Latest Available Price:**  
### {currency_symbol}{price:,.2f}

**Exchange:** {exchange or "N/A"}

This price is retrieved from market data and may represent the latest available trading price or most recent closing price, depending on market hours.

> ⚠️ **Note:** Stock prices change continuously during market hours. Please verify the latest quote before making an investment decision.
"""

    return response.strip()


@app.post("/chat")
def chat(data: ChatRequest):

    question = data.question.strip()


    if not question:

        return {
            "answer":
            "Please enter a question and I'll be happy to help."
        }


    if is_stock_price_question(question):

        print(
            "Stock price question detected:",
            question
        )


        company_name = extract_company_name(
            question
        )


        if company_name:

            stock_data = get_current_stock_price(
                company_name
            )


            return {
                "answer":
                create_stock_price_response(
                    stock_data
                )
            }



    answer = ask_financial_advisor(
        question
    )


    return {
        "answer": answer
    }



@app.get("/stock/{symbol}")
def stock_analysis(symbol: str):

    data = get_stock_info(
        symbol
    )

    return data



@app.get("/stock-analysis/{symbol}")
def stock_ai_analysis(symbol: str):

    return {
        "analysis":
        analyze_stock(symbol)
    }


@app.post("/portfolio-analysis")
def portfolio_analysis_endpoint(
    data: PortfolioRequest
):

    portfolio_data = analyze_portfolio(
        data.holdings
    )

    review = portfolio_ai_review(
        portfolio_data
    )

    return {

        "portfolio":
        portfolio_data,

        "ai_review":
        review

    }


@app.get("/financial-news")
def financial_news():

    return {
        "summary":
        summarize_news()
    }


@app.get("/predict-stock/{symbol}")
def predict_stock(symbol: str):

    return predict_stock_price(
        symbol
    )


@app.post("/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(
        User
    ).filter(
        User.username == data.username
    ).first()


    if existing_user:

        return {
            "message":
            "Username already exists"
        }


    new_user = User(

        username=data.username,

        email=data.email,

        password=hash_password(
            data.password
        )

    )


    db.add(
        new_user
    )

    db.commit()

    db.refresh(
        new_user
    )


    return {
        "message":
        "User Registered Successfully"
    }


@app.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(
        User
    ).filter(
        User.username == data.username
    ).first()


    if not user:

        return {
            "message":
            "Invalid Username"
        }


    if not verify_password(
        data.password,
        user.password
    ):

        return {
            "message":
            "Invalid Password"
        }


    token = create_access_token(
        {
            "sub":
            user.username
        }
    )


    return {

        "access_token":
        token,

        "token_type":
        "bearer"

    }