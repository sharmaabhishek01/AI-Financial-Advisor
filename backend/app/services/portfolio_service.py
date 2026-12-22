import yfinance as yf

from app.config import get_llm
from app.services.ticker_service import get_ticker


def analyze_portfolio(portfolio):
    """portfolio maps a symbol or company name to the amount invested."""

    holdings = {}
    unknown = []

    for name, amount in portfolio.items():
        symbol = get_ticker(name)
        if symbol is None:
            unknown.append(name)
        else:
            holdings[symbol] = holdings.get(symbol, 0) + amount

    if unknown:
        raise ValueError("Couldn't find these stocks: " + ", ".join(unknown))

    total_investment = sum(holdings.values())

    stocks = []

    for symbol, amount in holdings.items():

        try:
            info = yf.Ticker(symbol).info
        except Exception:
            info = {}

        stocks.append({
            "symbol": symbol,
            "company": info.get("longName") or info.get("shortName") or symbol,
            "sector": info.get("sector", "Unknown"),
            "currency": info.get("currency", "USD"),
            "investment": amount,
            "percentage": round((amount / total_investment) * 100, 2)
        })

    return {
        "total_investment": total_investment,
        "stocks": stocks
    }


def portfolio_ai_review(portfolio_data):

    prompt = f"""
You are a professional CFA and Financial Advisor.

Analyze the following investment portfolio. Amounts are in the unit the user entered
(currency shown per stock); do not convert currencies.

Portfolio Data:
{portfolio_data}

Return the response ONLY in proper GitHub Markdown.

Use this exact structure.

# 📊 Portfolio Summary

| Symbol | Company | Sector | Investment | Allocation |
|---------|----------|---------|------------|------------|

Fill the table using the portfolio.

---

# ⚠ Risk Analysis

Give:

- Overall Risk Score (1-10)
- Risk Level (Low/Medium/High)
- Explanation

---

# 📈 Diversification Analysis

Explain whether the portfolio is diversified.

Mention:

- Sector concentration
- Strengths
- Weaknesses

---

# 💡 Investment Suggestions

Provide 5 bullet points.

Example:

- Increase Healthcare exposure.
- Reduce Technology allocation.
- Add Banking ETF.
- Add Gold ETF.
- Keep emergency fund.

---

# ⭐ Overall Rating

Give a rating out of 10.

Example:

Portfolio Rating: **8.5 / 10**

---

# 📌 Final Recommendation

Write a professional conclusion in 4-5 sentences.

IMPORTANT:

Return ONLY Markdown.

Do NOT use code blocks.

Do NOT escape tables.

Do NOT output JSON.
"""

    response = get_llm().invoke(prompt)

    return response.content