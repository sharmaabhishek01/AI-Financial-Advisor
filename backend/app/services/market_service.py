import time
from concurrent.futures import ThreadPoolExecutor

import yfinance as yf

MARKETS = [
    ("^NSEI", "Nifty 50", ""),
    ("^BSESN", "Sensex", ""),
    ("^GSPC", "S&P 500", ""),
    ("^IXIC", "Nasdaq", ""),
    ("GC=F", "Gold (per oz)", "$"),
    ("INR=X", "USD / INR", "₹"),
]
CACHE_SECONDS = 120
_cache = {"time": 0.0, "data": []}


def _quote(item):
    symbol, name, prefix = item
    try:
        closes = yf.Ticker(symbol).history(period="5d")["Close"].dropna()
        if len(closes) < 2:
            return None
        last, previous = float(closes.iloc[-1]), float(closes.iloc[-2])
        return {
            "symbol": symbol,
            "name": name,
            "prefix": prefix,
            "price": round(last, 2),
            "change_percent": round((last - previous) / previous * 100, 2),
        }
    except Exception as e:
        print(f"Market quote error for {symbol}:", e)
        return None


def get_market_overview() -> list[dict]:
    if time.time() - _cache["time"] < CACHE_SECONDS and _cache["data"]:
        return _cache["data"]

    with ThreadPoolExecutor(max_workers=len(MARKETS)) as pool:
        data = [q for q in pool.map(_quote, MARKETS) if q]

    if data:
        _cache.update(time=time.time(), data=data)
    return data or _cache["data"]
