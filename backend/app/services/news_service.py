import requests

from app.config import NEWS_API_KEY, get_llm


def get_financial_news() -> list[dict]:
    if not NEWS_API_KEY:
        raise RuntimeError("Missing NEWS_API_KEY in .env")
    response = requests.get(
        "https://newsapi.org/v2/everything",
        params={"q": 'finance OR "stock market"', "language": "en", "sortBy": "publishedAt", "pageSize": 6},
        headers={"X-Api-Key": NEWS_API_KEY},
        timeout=15,
    )
    response.raise_for_status()
    return response.json().get("articles", [])


def summarize_news() -> dict:
    articles = get_financial_news()
    sources = [
        {"title": a.get("title"), "source": (a.get("source") or {}).get("name"), "url": a.get("url")}
        for a in articles
        if a.get("title") and a.get("url")
    ]
    if not articles:
        return {"summary": "No financial news is available right now.", "sources": []}

    news_text = "\n\n".join(f"Title: {a.get('title')}\nDescription: {a.get('description')}" for a in articles)
    prompt = f"""Summarize these financial news articles in Markdown.
Cover: major market trends, opportunities, risks and investor takeaways.
Use only the information given. Do not invent figures.

{news_text}"""
    return {"summary": get_llm().invoke(prompt).content, "sources": sources}
