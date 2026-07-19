import os
import yfinance as yf
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)


def analyze_portfolio(portfolio):

    total_investment = sum(portfolio.values())

    stocks = []

    for symbol, amount in portfolio.items():

        stock = yf.Ticker(symbol)
        info = stock.info

        stocks.append({
            "symbol": symbol,
            "company": info.get("longName", symbol),
            "sector": info.get("sector", "Unknown"),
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

Analyze the following investment portfolio.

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

    response = llm.invoke(prompt)

    return response.content