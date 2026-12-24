import time

from fastapi import APIRouter, Depends, HTTPException, Response

from app.config import GROQ_MODEL
from app.schemas import ChatRequest, PortfolioRequest
from app.security import require_user
from app.services.market_service import get_market_overview
from app.services.news_service import summarize_news
from app.services.portfolio_service import analyze_portfolio, portfolio_ai_review
from app.services.price_service import answer_price_question
from app.services.rag_service import ask_financial_advisor
from app.services.stock_service import analyze_stock, get_stock_info

# Every route here needs a valid login token
router = APIRouter(tags=["advisor"], dependencies=[Depends(require_user)])

AI_ERROR = "The AI service is unavailable right now. Please try again in a moment."


@router.post("/chat")
def chat(data: ChatRequest, response: Response):
    started = time.perf_counter()
    question = data.question.strip()
    if not question:
        raise HTTPException(422, "Please enter a question.")

    answer = answer_price_question(question)
    if answer:
        total = time.perf_counter() - started
        print(f"[chat] live price answer in {total:.2f}s")
        response.headers["Server-Timing"] = f"total;dur={total * 1000:.0f}"
        return {"answer": answer, "model": None, "model_seconds": None, "total_seconds": round(total, 2)}

    try:
        history = [m.model_dump() for m in data.history]
        answer, model_seconds = ask_financial_advisor(question, history)
    except Exception as e:
        print("Chat error:", e)
        raise HTTPException(502, AI_ERROR)

    # Also visible in the browser: DevTools > Network > chat > Timing
    total = time.perf_counter() - started
    response.headers["Server-Timing"] = f"total;dur={total * 1000:.0f}"
    return {
        "answer": answer,
        "model": GROQ_MODEL,
        "model_seconds": round(model_seconds, 2),
        "total_seconds": round(total, 2),
    }


def _stock_or_404(symbol: str) -> dict:
    data = get_stock_info(symbol)
    if "error" in data:
        raise HTTPException(404, data["error"])
    return data


@router.get("/stock/{symbol}")
def stock(symbol: str):
    return _stock_or_404(symbol)


@router.get("/stock-analysis/{symbol}")
def stock_analysis(symbol: str):
    data = _stock_or_404(symbol)
    try:
        return {"analysis": analyze_stock(data)}
    except Exception as e:
        print("Stock analysis error:", e)
        raise HTTPException(502, AI_ERROR)


@router.post("/portfolio-analysis")
def portfolio(data: PortfolioRequest):
    holdings = {name.strip(): amount for name, amount in data.holdings.items() if name.strip() and amount > 0}
    if not holdings:
        raise HTTPException(422, "Add at least one stock with an amount above zero.")

    try:
        result = analyze_portfolio(holdings)
    except ValueError as e:
        raise HTTPException(422, str(e))

    try:
        return {"portfolio": result, "ai_review": portfolio_ai_review(result)}
    except Exception as e:
        print("Portfolio review error:", e)
        raise HTTPException(502, AI_ERROR)


@router.get("/financial-news")
def news():
    try:
        return summarize_news()
    except Exception as e:
        print("News error:", e)
        raise HTTPException(502, "Unable to fetch financial news. Check NEWS_API_KEY and try again.")


@router.get("/market-overview")
def market_overview():
    return {"markets": get_market_overview()}
