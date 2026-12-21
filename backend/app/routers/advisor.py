from fastapi import APIRouter, Depends, HTTPException

from app.schemas import ChatRequest, PortfolioRequest
from app.security import require_user
from app.services.news_service import summarize_news
from app.services.portfolio_service import analyze_portfolio, portfolio_ai_review
from app.services.prediction_service import predict_stock_price
from app.services.price_service import answer_price_question
from app.services.rag_service import ask_financial_advisor
from app.services.stock_service import analyze_stock, get_stock_info

# Every route here needs a valid login token
router = APIRouter(tags=["advisor"], dependencies=[Depends(require_user)])


@router.post("/chat")
def chat(data: ChatRequest):
    question = data.question.strip()
    if not question:
        raise HTTPException(422, "Please enter a question.")
    return {"answer": answer_price_question(question) or ask_financial_advisor(question)}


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
    return {"analysis": analyze_stock(_stock_or_404(symbol))}


@router.get("/predict-stock/{symbol}")
def predict(symbol: str):
    return predict_stock_price(symbol)


@router.post("/portfolio-analysis")
def portfolio(data: PortfolioRequest):
    holdings = {s.strip().upper(): a for s, a in data.holdings.items() if s.strip() and a > 0}
    if not holdings:
        raise HTTPException(422, "Add at least one stock with an amount above zero.")
    result = analyze_portfolio(holdings)
    return {"portfolio": result, "ai_review": portfolio_ai_review(result)}


@router.get("/financial-news")
def news():
    try:
        return {"summary": summarize_news()}
    except Exception as e:
        print("News error:", e)
        raise HTTPException(502, "Unable to fetch financial news. Try again later.")
