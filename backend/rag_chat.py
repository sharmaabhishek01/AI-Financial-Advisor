
import os
import re
import requests
import yfinance as yf

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


db = FAISS.load_local(
    "../vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)


llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile"
)

def is_stock_price_question(query):

    query = query.lower().strip()

    stock_price_keywords = [

        "stock price",
        "share price",
        "current price",
        "latest price",
        "today price",
        "today's price",
        "current stock price",
        "latest stock price",
        "today stock price",
        "today's stock price",
        "share value",
        "stock value",
        "market price",
        "price of",
        "price for"

    ]

    return any(
        keyword in query
        for keyword in stock_price_keywords
    )

def extract_company_name(query):

    query = query.strip()

    query = query.replace("?", "").strip()

    query = re.sub(
        r"\s+",
        " ",
        query
    )

    patterns = [

        r"what is the current stock price of (.+)",
        r"what is the current price of (.+)",

        r"what is the latest stock price of (.+)",
        r"what is the latest price of (.+)",

        r"what is today's stock price of (.+)",
        r"what is the today's stock price of (.+)",

        r"what is today's price of (.+)",
        r"what is the today price of (.+)",

        r"what is the stock price of (.+)",
        r"what is the share price of (.+)",

        r"what is the market price of (.+)",

        r"tell me the stock price of (.+)",
        r"tell me the current stock price of (.+)",
        r"tell me the current price of (.+)",
        r"tell me the latest price of (.+)",

        r"give me the stock price of (.+)",
        r"give me the current price of (.+)",
        r"give me the latest price of (.+)",

        r"what is the price of (.+)",
        r"what's the price of (.+)",

        r"price of (.+)",
        r"current price of (.+)",
        r"latest price of (.+)",
        r"stock price of (.+)",
        r"share price of (.+)",

        r"today stock price of (.+)",
        r"today's stock price of (.+)"

    ]

    query_lower = query.lower()

    for pattern in patterns:

        match = re.search(
            pattern,
            query_lower
        )

        if match:

            company_name = match.group(1).strip()

            return company_name

    return None

def get_stock_ticker(company_name):

    try:

        company_name = company_name.strip()

        if not company_name:

            return None


        direct_symbol = company_name.upper()

        try:

            direct_stock = yf.Ticker(
                direct_symbol
            )

            direct_history = direct_stock.history(
                period="5d",
                interval="1d"
            )

            if not direct_history.empty:

                print(
                    "Direct ticker found:",
                    direct_symbol
                )

                return direct_symbol

        except Exception:

            pass

        url = (
            "https://query1.finance.yahoo.com/"
            "v1/finance/search"
        )

        params = {

            "q": company_name,

            "quotesCount": 20,

            "newsCount": 0

        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        if response.status_code != 200:

            print(
                "Yahoo Finance search failed:",
                response.status_code
            )

            return None


        data = response.json()

        quotes = data.get(
            "quotes",
            []
        )


        if not quotes:

            return None


        equity_results = [

            quote

            for quote in quotes

            if quote.get("quoteType") == "EQUITY"

        ]


        if not equity_results:

            return None

        search_text = company_name.lower()


        for quote in equity_results:

            symbol = quote.get(
                "symbol",
                ""
            )

            short_name = quote.get(
                "shortname",
                ""
            )

            long_name = quote.get(
                "longname",
                ""
            )

            combined_name = (
                f"{short_name} {long_name}"
            ).lower()


            if search_text in combined_name:

                print(
                    "Matched company:",
                    company_name
                )

                print(
                    "Found ticker:",
                    symbol
                )

                return symbol


        symbol = equity_results[0].get(
            "symbol"
        )


        print(
            "Fallback ticker:",
            symbol
        )


        return symbol


    except Exception as e:

        print(
            "Ticker search error:",
            e
        )

        return None



def get_current_stock_price(company_name):

    try:

        ticker_symbol = get_stock_ticker(
            company_name
        )


        if not ticker_symbol:

            return None


        print(
            "Company searched:",
            company_name
        )

        print(
            "Ticker found:",
            ticker_symbol
        )


        stock = yf.Ticker(
            ticker_symbol
        )


        history = stock.history(
            period="5d",
            interval="1d"
        )


        if history.empty:

            return None


        close_prices = (
            history["Close"]
            .dropna()
        )


        if close_prices.empty:

            return None


        latest_price = close_prices.iloc[-1]



        try:

            info = stock.info

        except Exception:

            info = {}


        company = info.get(
            "longName"
        )


        if not company:

            company = info.get(
                "shortName"
            )


        if not company:

            company = company_name.title()


        currency = info.get(
            "currency"
        )


        if not currency:

            # Infer currency from exchange if necessary
            if ticker_symbol.endswith(".NS") or \
               ticker_symbol.endswith(".BO"):

                currency = "INR"

            else:

                currency = "USD"


        return {

            "symbol": ticker_symbol,

            "company": company,

            "price": float(
                latest_price
            ),

            "currency": currency

        }


    except Exception as e:

        print(
            "Stock price error:",
            e
        )

        return None


def format_stock_price(
    price,
    currency
):

    if currency == "INR":

        return f"₹{price:,.2f}"

    elif currency == "USD":

        return f"${price:,.2f}"

    elif currency == "GBP":

        return f"£{price:,.2f}"

    elif currency == "EUR":

        return f"€{price:,.2f}"

    elif currency == "JPY":

        return f"¥{price:,.2f}"

    else:

        return f"{price:,.2f} {currency}"



def create_stock_price_response(
    stock_data
):

    company = stock_data["company"]

    symbol = stock_data["symbol"]

    price = stock_data["price"]

    currency = stock_data["currency"]


    formatted_price = format_stock_price(
        price,
        currency
    )


    response = f"""
📈 **{company} ({symbol})**

The latest available market price is:

### **{formatted_price}**

**Market Information**

| Information | Details |
|---|---|
| Company | {company} |
| Ticker | {symbol} |
| Latest Available Price | {formatted_price} |
| Currency | {currency} |

> ℹ️ **Market Data:** Stock prices can change continuously during market hours. The displayed value represents the latest available market data retrieved by the application and may be delayed.

**Disclaimer:** This information is provided for educational and informational purposes only and should not be considered financial advice.
"""

    return response.strip()



def get_out_of_domain_response():

    return """
I'm your **AI Financial Advisor** 🤖

I can help you with:

- 📈 Stocks and stock prices
- 💰 Investments
- 💼 Portfolio analysis
- 📊 Financial markets
- 📰 Financial news
- 🏦 Banking and mutual funds
- 💡 Personal finance
- 📚 Financial concepts

Please ask me a finance-related question, and I'll be happy to help.
""".strip()



def ask_financial_advisor(query):

    query = query.strip()


    if not query:

        return """
Please enter a question related to finance.

For example:

- What is today's stock price of Infosys?
- What is the current price of Nvidia?
- What is a mutual fund?
- Explain portfolio diversification.
""".strip()

    if is_stock_price_question(query):

        print(
            "Stock price question detected."
        )


        company_name = extract_company_name(
            query
        )


        if company_name:

            print(
                "Extracted company:",
                company_name
            )


            # Get stock information
            stock_data = get_current_stock_price(
                company_name
            )

            if stock_data:

                return create_stock_price_response(
                    stock_data
                )


            return f"""
I couldn't find reliable market data for **{company_name}**.

Please check the company name or provide its stock ticker symbol.

For example:

- `AAPL`
- `NVDA`
- `TSLA`
- `INFY.NS`
- `TCS.NS`

You can also enter the full company name, such as:

**"What is today's stock price of Nvidia?"**
""".strip()

    docs_with_scores = db.similarity_search_with_score(
        query,
        k=3
    )

    if len(docs_with_scores) == 0:

        response = llm.invoke(

            f"""
You are a professional AI Financial Advisor.

Your role is to help users with finance-related topics.

You can answer questions about:

- Stocks
- Investments
- Portfolio management
- Financial markets
- Financial news
- Personal finance
- Mutual funds
- Banking
- Financial planning
- Economics

If the user's question is unrelated to finance, do not answer it.

Instead, respond professionally with:

"I'm your AI Financial Advisor. I can help you with stocks, investments, portfolios, financial markets, financial news, and personal finance. Please ask me a finance-related question."

User Question:

{query}
"""
        )

        return response.content


    best_score = docs_with_scores[0][1]


    print(
        "Best RAG Score:",
        best_score
    )


    if best_score > 1.0:

        response = llm.invoke(

            f"""
You are a professional AI Financial Advisor.

You ONLY answer questions related to finance.

Supported topics include:

- Stocks
- Investments
- Portfolio analysis
- Financial markets
- Financial news
- Personal finance
- Mutual funds
- Banking
- Financial planning
- Economics

If the user's question is unrelated to finance, politely refuse.

Use this response:

"I'm your AI Financial Advisor. I can help you with stocks, investments, portfolios, financial markets, financial news, and personal finance. Please ask me a finance-related question."

For finance-related questions:

1. Answer professionally.
2. Be clear and concise.
3. Do not invent facts.
4. Do not claim to have real-time market data.
5. Current stock-price questions are handled separately by the application.

User Question:

{query}
"""
        )

        return response.content


    docs = [

        doc

        for doc, score in docs_with_scores

    ]


    context = "\n\n".join(

        [
            doc.page_content

            for doc in docs
        ]

    )

    prompt = f"""
You are a professional AI Financial Advisor.

Answer the user's question using the financial context provided below.

==============================
FINANCIAL CONTEXT
==============================

{context}

==============================
USER QUESTION
==============================

{query}

==============================
INSTRUCTIONS
==============================

1. Answer clearly and professionally.

2. Stay within the financial domain.

3. Use the provided context when relevant.

4. Do not invent information.

5. If the context does not contain enough information, clearly say that more information is required.

6. Do not provide real-time stock prices from your own knowledge.

7. Real-time stock prices are handled separately by the application.

8. Use Markdown when it improves readability.

9. Keep the response useful and easy to understand.

Answer the user now.
"""


    response = llm.invoke(
        prompt
    )


    return response.content