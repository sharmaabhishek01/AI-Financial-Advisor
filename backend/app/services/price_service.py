"""Answers 'what is the price of X?' chat questions with live market data."""
import re

import yfinance as yf

from app.services.ticker_service import get_ticker

PRICE_PATTERN = re.compile(
    r"\b(?:(?:stock|share|current|latest|market|today'?s?)\s+)*(?:price|value)\s+(?:of|for)\s+(.+?)\s*\??$",
    re.IGNORECASE,
)
SYMBOLS = {"INR": "₹", "USD": "$", "GBP": "£", "EUR": "€", "JPY": "¥"}


def answer_price_question(question: str) -> str | None:
    """Return a Markdown answer, or None if this is not a stock price question."""
    match = PRICE_PATTERN.search(question.strip())
    if not match:
        return None

    name = re.sub(r"\b(stock|share|company|today)\b", "", match.group(1), flags=re.IGNORECASE).strip()
    ticker = get_ticker(name)
    if not ticker:
        return None

    try:
        stock = yf.Ticker(ticker)
        price = float(stock.history(period="5d")["Close"].dropna().iloc[-1])
        # Comes with the history request, so no slow extra stock.info call
        info = stock.history_metadata or {}
    except Exception as e:
        print("Stock price error:", e)
        return f"I couldn't get market data for **{name}** right now. Please try again."

    currency = info.get("currency", "USD")
    company = info.get("longName") or ticker
    return (
        f"### {company} (`{ticker}`)\n\n"
        f"**Latest price:** {SYMBOLS.get(currency, currency + ' ')}{price:,.2f}\n\n"
        "> Market data may be delayed. Verify the live quote before investing."
    )
