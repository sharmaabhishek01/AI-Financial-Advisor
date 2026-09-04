import os
import re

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
    model_name="openai/gpt-oss-20b"
)

FINANCE_KEYWORDS = [

    # Stocks
    "stock",
    "stocks",
    "share",
    "shares",
    "equity",
    "market",

    # Investment
    "investment",
    "invest",
    "investing",
    "investor",
    "return",
    "returns",
    "profit",
    "loss",

    # Mutual Funds
    "mutual fund",
    "mutual funds",
    "sip",
    "systematic investment plan",
    "nav",
    "aum",

    # Portfolio
    "portfolio",
    "diversification",
    "asset allocation",

    # Banking
    "bank",
    "banking",
    "loan",
    "interest",
    "emi",

    # Personal finance
    "saving",
    "savings",
    "budget",
    "tax",
    "insurance",
    "retirement",
    "pension",

    # Financial markets
    "nifty",
    "sensex",
    "nasdaq",
    "dow jones",
    "market cap",
    "pe ratio",
    "dividend",

    # Trading
    "trading",
    "trader",
    "forex",
    "option",
    "options",
    "futures",

    # Economics
    "inflation",
    "gdp",
    "economy",
    "economic"
]

def is_finance_question(query):

    query_lower = query.lower()

    for keyword in FINANCE_KEYWORDS:

        if keyword in query_lower:
            return True

    return False


def out_of_scope_response():

    return (
        "I'm your AI Financial Advisor, so I can help you with "
        "finance-related topics such as stocks, investments, "
        "mutual funds, SIPs, portfolios, financial markets, "
        "financial news, and personal finance. "
        "Please ask me a finance-related question and I'll be happy to help."
    )

def ask_financial_advisor(query):

    query = query.strip()

    if not query:

        return (
            "Please enter a question about stocks, investments, "
            "SIPs, mutual funds, portfolios, or personal finance."
        )

    if not is_finance_question(query):

        return out_of_scope_response()

    try:

        docs_with_scores = db.similarity_search_with_score(
            query,
            k=4
        )

    except Exception as e:

        print("Vector search error:", e)

        docs_with_scores = []


    relevant_docs = []

    for doc, score in docs_with_scores:

        print(
            "PDF similarity score:",
            score
        )

        if score < 1.0:

            relevant_docs.append(doc)

    if relevant_docs:

        context = "\n\n".join(
            [
                doc.page_content
                for doc in relevant_docs
            ]
        )

        prompt = f"""
You are an AI Financial Advisor.

Answer the user's question professionally and clearly.

You have access to information from the financial knowledge base
below.

IMPORTANT RULES:

1. Use the provided knowledge base when it contains relevant
   information.
2. You may also use your general financial knowledge to explain
   the answer.
3. Do not say that you cannot answer simply because the answer
   is not completely present in the knowledge base.
4. If the knowledge base does not contain enough information,
   supplement the answer using your general financial knowledge.
5. Do not invent specific financial data.
6. For current stock prices or real-time market information,
   the application should use market APIs instead of guessing.
7. Keep the answer professional and easy to understand.

Knowledge Base:
----------------
{context}
----------------

User Question:
{query}

Give a helpful financial answer.
"""

        response = llm.invoke(prompt)

        return response.content

    prompt = f"""
You are an AI Financial Advisor.

The user has asked a finance-related question.

The application's PDF knowledge base does not contain
sufficient information to answer this specific question.

Therefore, answer using your general financial knowledge.

IMPORTANT RULES:

1. Give a useful and accurate answer.
2. Do NOT say:
   - "I don't have this information."
   - "I cannot answer."
   - "This information is not in my knowledge base."
3. Explain concepts in simple and professional language.
4. If the question asks about a concept such as SIP, mutual funds,
   diversification, compound interest, stocks, or investing,
   explain it clearly.
5. If the question asks for current market data, do not invent
   numbers. The application should obtain current data from an API.
6. Mention uncertainty when appropriate.
7. Do not provide personalized financial advice as a guaranteed
   recommendation.

User Question:
{query}

Provide a professional financial answer.
"""

    response = llm.invoke(prompt)

    return response.content