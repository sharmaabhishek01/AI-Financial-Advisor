import os
import requests
import yfinance as yf

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from stock_prediction import predict_stock_price


load_dotenv()


llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)


# -----------------------------------------
# Search Company Name -> Stock Ticker
# -----------------------------------------

def get_ticker(company_name):

    try:

        url = "https://query1.finance.yahoo.com/v1/finance/search"

        params = {
            "q": company_name,
            "quotesCount": 10,
            "newsCount": 0
        }

        response = requests.get(
            url,
            params=params,
            timeout=5
        )

        data = response.json()

        quotes = data.get("quotes", [])

        if not quotes:
            return None

        # Prefer actual stocks (EQUITY)
        for quote in quotes:

            if quote.get("quoteType") == "EQUITY":

                return quote.get("symbol")

        # Fallback
        return quotes[0].get("symbol")

    except Exception:

        return None


# -----------------------------------------
# Stock Information
# -----------------------------------------

def get_stock_info(symbol):

    try:

        # Convert company name into ticker
        ticker = get_ticker(symbol)

        if ticker is None:

            ticker = symbol.upper()

        stock = yf.Ticker(ticker)

        info = stock.info

        prediction = predict_stock_price(ticker)

        if "error" in prediction:

            return prediction

        return {

            "symbol": ticker,

            "company": info.get("longName", "Unknown"),

            "sector": info.get("sector", "Unknown"),

            "industry": info.get("industry", "Unknown"),

            "currency": info.get("currency", "USD"),

            "market_cap": info.get("marketCap"),

            "pe_ratio": info.get("trailingPE"),

            "current_price": prediction["current_price"],

            "predicted_price": prediction["predicted_price"],

            "expected_change_percent":
                prediction["expected_change_percent"],

            "recommendation":
                prediction["recommendation"],

            "model_mae":
                prediction["model_mae"]

        }

    except Exception as e:

        return {

            "error": str(e)

        }


# -----------------------------------------
# AI Stock Analysis
# -----------------------------------------

def analyze_stock(symbol):

    data = get_stock_info(symbol)

    if "error" in data:

        return data["error"]

    prompt = f"""
You are an experienced Financial Advisor and Equity Research Analyst.

Analyze the following stock information.

Stock Details

{data}

Prepare a professional report in Markdown.

# Company Overview

Explain what the company does in 3-4 lines.

# Financial Snapshot

Create a table containing

- Company
- Sector
- Industry
- Current Price
- Predicted Price
- Expected Price Change (%)
- Market Capitalization
- PE Ratio

# Growth Opportunities

Mention major growth drivers.

# Potential Risks

Mention possible business risks.

# Technical Insight

Explain what the machine learning prediction indicates.

Current Price:
{data["current_price"]}

Predicted Price:
{data["predicted_price"]}

Expected Change:
{data["expected_change_percent"]}%

Recommendation:
{data["recommendation"]}

# Investment Recommendation

Clearly mention one of

- BUY
- HOLD
- SELL

Explain why.

# Disclaimer

Mention that this prediction is generated using a Machine Learning model trained on historical stock data and should not be considered financial advice.
"""

    response = llm.invoke(prompt)

    return response.content