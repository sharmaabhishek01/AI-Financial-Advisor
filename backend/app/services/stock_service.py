import yfinance as yf

from app.config import get_llm
from app.services.prediction_service import predict_stock_price
from app.services.ticker_service import get_ticker


def get_stock_info(symbol: str) -> dict:
    try:
        ticker = get_ticker(symbol)
        if ticker is None:
            return {"error": f"Could not find a stock for '{symbol}'. Check the company name or ticker."}

        prediction = predict_stock_price(ticker)
        if "error" in prediction:
            return prediction

        info = yf.Ticker(ticker).info
        return {
            "symbol": ticker,
            "company": info.get("longName") or info.get("shortName") or ticker,
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "currency": info.get("currency", "USD"),
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            **prediction,
        }
    except Exception as e:
        print("Stock info error:", e)
        return {"error": "Unable to fetch stock details right now."}


def analyze_stock(data: dict) -> str:
    prompt = f"""You are an equity research analyst. Using only this data:

{data}

Write Markdown with: Company Overview, Financial Snapshot (table), Growth Opportunities,
Potential Risks, what the machine learning prediction indicates, and a BUY/HOLD/SELL view.
Do not invent numbers. State that the prediction is an estimate, not financial advice."""
    return get_llm().invoke(prompt).content
