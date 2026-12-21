import requests
import yfinance as yf

SEARCH_URL = "https://query1.finance.yahoo.com/v1/finance/search"


def _has_history(ticker: str) -> bool:
    try:
        return not yf.Ticker(ticker).history(period="5d", auto_adjust=False).empty
    except Exception:
        return False


def get_ticker(name: str) -> str | None:
    """Turn a company name or symbol into a Yahoo Finance ticker."""
    name = name.strip()
    if not name:
        return None

    if " " not in name and _has_history(name.upper()):
        return name.upper()

    try:
        response = requests.get(
            SEARCH_URL,
            params={"q": name, "quotesCount": 10, "newsCount": 0},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        response.raise_for_status()
        for quote in response.json().get("quotes", []):
            symbol = quote.get("symbol")
            if quote.get("quoteType") == "EQUITY" and symbol and _has_history(symbol):
                return symbol
    except Exception as e:
        print("Ticker search error:", e)

    return None
