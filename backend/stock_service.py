import os
import requests
import yfinance as yf
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from stock_prediction import predict_stock_price


load_dotenv()



llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)



def get_ticker(company_name):

    try:

        company_name = company_name.strip()

        if not company_name:
            return None

        possible_ticker = company_name.upper()

        try:

            test_stock = yf.Ticker(possible_ticker)

            history = test_stock.history(
                period="5d",
                auto_adjust=False
            )

            if not history.empty:
                return possible_ticker

        except Exception:
            pass


        url = "https://query1.finance.yahoo.com/v1/finance/search"

        params = {
            "q": company_name,
            "quotesCount": 20,
            "newsCount": 0
        }

        response = requests.get(
            url,
            params=params,
            timeout=10,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        data = response.json()

        quotes = data.get("quotes", [])

        if not quotes:
            return None

        for quote in quotes:

            quote_type = quote.get("quoteType")

            ticker = quote.get("symbol")

            if quote_type != "EQUITY":
                continue

            if not ticker:
                continue

            try:

                stock = yf.Ticker(ticker)

                history = stock.history(
                    period="5d",
                    auto_adjust=False
                )

                if not history.empty:

                    print(
                        f"Company: {company_name} -> "
                        f"Ticker: {ticker}"
                    )

                    return ticker

            except Exception:

                continue

        return None

    except Exception as e:

        print("Ticker search error:", e)

        return None


def get_current_stock_price(question):

    try:

        patterns = [
            r"stock price of (.+)",
            r"share price of (.+)",
            r"current price of (.+)",
            r"price of (.+)",
            r"stock price for (.+)",
            r"share price for (.+)",
            r"current price for (.+)",
            r"how much is (.+) trading at",
        ]

        company_name = None

        for pattern in patterns:

            match = re.search(
                pattern,
                question,
                re.IGNORECASE
            )

            if match:

                company_name = match.group(1)

                break

        if not company_name:

            return (
                "Please provide a valid company or stock name. "
                "For example: What is the current stock price of Tesla?"
            )

        company_name = company_name.strip()

        company_name = re.sub(
            r"\?$",
            "",
            company_name
        ).strip()

        ticker = get_ticker(company_name)

        if not ticker:

            return (
                f"I could not find a publicly listed stock "
                f"matching '{company_name}'. Please check the "
                f"company name or stock symbol."
            )

        stock = yf.Ticker(ticker)

        info = stock.info

        current_price = (
            info.get("currentPrice")
            or info.get("regularMarketPrice")
            or info.get("previousClose")
        )


        if current_price is None:

            return (
                f"I found {info.get('longName', company_name)} "
                f"({ticker}), but the current market price "
                f"is not available right now."
            )


        currency = info.get(
            "currency",
            "USD"
        )


        company = info.get(
            "longName",
            company_name
        )

        return f"""
### 📈 {company}

**Stock Symbol:** `{ticker}`

**Current Price:** {currency} {current_price}

This is the latest market price available through the market data provider.

> **Note:** Market prices can change during trading hours. The displayed price may be delayed depending on the data provider.
"""


    except Exception as e:

        print(
            "Stock Price Error:",
            str(e)
        )

        return (
            "I was unable to retrieve the stock price "
            "at the moment. Please try again."
        )



def get_stock_info(symbol):

    try:


        ticker = get_ticker(symbol)

        if ticker is None:

            return {
                "error":
                    f"Could not find a valid stock for '{symbol}'. "
                    "Please enter a valid company name or stock ticker."
            }

        print("Using ticker:", ticker)


        stock = yf.Ticker(ticker)

        # Get information
        info = stock.info


        history = stock.history(
            period="5d",
            auto_adjust=False
        )

        if history.empty:

            return {
                "error":
                    f"No market data available for {ticker}."
            }

    

        current_price = float(
            history["Close"].dropna().iloc[-1]
        )


        prediction = predict_stock_price(ticker)

        if "error" in prediction:

            return {
                "error": prediction["error"]
            }


        return {

            "symbol": ticker,

            "company": info.get(
                "longName"
            ) or info.get(
                "shortName"
            ) or ticker,

            "sector": info.get(
                "sector",
                "N/A"
            ),

            "industry": info.get(
                "industry",
                "N/A"
            ),

            "currency": info.get(
                "currency",
                "USD"
            ),

            "market_cap": info.get(
                "marketCap"
            ),

            "pe_ratio": info.get(
                "trailingPE"
            ),

            "current_price": prediction[
                "current_price"
            ],

            "predicted_price": prediction[
                "predicted_price"
            ],

            "expected_change_percent": prediction[
                "expected_change_percent"
            ],

            "recommendation": prediction[
                "recommendation"
            ],

            "model_mae": prediction[
                "model_mae"
            ]

        }

    except Exception as e:

        print("Stock info error:", e)

        return {
            "error": str(e)
        }


def analyze_stock(symbol):

    data = get_stock_info(symbol)

    if "error" in data:

        return data["error"]

    prompt = f"""

You are an experienced Financial Advisor and
Equity Research Analyst.

Analyze the following stock information.

Stock Information:

{data}


IMPORTANT RULES:

1. Use ONLY the stock information provided below.
2. Do not invent financial numbers.
3. Clearly explain that the predicted price comes
   from a machine learning model.
4. Do not guarantee future stock performance.


# Company Overview

Explain what the company does in 3-4 lines.


# Financial Snapshot

Create a Markdown table containing:

- Company
- Stock Symbol
- Sector
- Industry
- Current Price
- Predicted Price
- Expected Price Change (%)
- Market Capitalization
- PE Ratio


# Growth Opportunities

Mention possible growth drivers.


# Potential Risks

Mention possible business risks.


# Technical Insight

Explain what the machine learning model indicates.

Current Price:

{data["current_price"]}

Predicted Price:

{data["predicted_price"]}

Expected Change:

{data["expected_change_percent"]}%


Recommendation:

{data["recommendation"]}


# Investment Recommendation

Clearly mention:

BUY / HOLD / SELL

Explain the reasoning based on the
machine learning prediction.


# Disclaimer

This analysis is generated using historical
market data and a machine learning model.

It is for educational and informational purposes
only and should not be considered financial advice.

"""

    response = llm.invoke(prompt)

    return response.content