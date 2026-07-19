import os
import requests
from dotenv import load_dotenv

load_dotenv()

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
from langchain_groq import ChatGroq

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)

def summarize_news():

    articles = get_financial_news()

    news_text = ""

    for article in articles:

        news_text += f"""
Title: {article['title']}

Description:
{article['description']}
        """

    prompt = f"""
Summarize these financial news articles.

Mention:

1. Major Market Trends
2. Opportunities
3. Risks
4. Investor Takeaways

News:
{news_text}
"""

    response = llm.invoke(prompt)

    return response.content

def get_financial_news():

    url = (
        f"https://newsapi.org/v2/everything?"
        f"q=finance OR stock market"
        f"&language=en"
        f"&sortBy=publishedAt"
        f"&apiKey={NEWS_API_KEY}"
    )

    response = requests.get(url)

    data = response.json()

    return data["articles"][:5]