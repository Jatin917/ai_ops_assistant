import os
import httpx
from datetime import datetime, timedelta

NEWS_API_URL = "https://newsapi.org/v2/top-headlines"
NEWS_EVERYTHING_URL = "https://newsapi.org/v2/everything"

# Valid categories for top-headlines
CATEGORIES = {"business", "entertainment", "general", "health", "science", "sports", "technology"}


async def get_headlines(topic: str, limit: int = 10) -> list[dict]:
    """
    Fetch latest news headlines by topic.
    If topic is a category (e.g. technology, sports), use top-headlines; else search everything.
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        raise ValueError("NEWS_API_KEY not set in environment")

    topic_lower = topic.strip().lower()
    async with httpx.AsyncClient() as client:
        if topic_lower in CATEGORIES:
            res = await client.get(
                NEWS_API_URL,
                params={
                    "category": topic_lower,
                    "pageSize": limit,
                    "country": "in",
                    "apiKey": api_key,
                },
            )
        else:
            from_date = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
            res = await client.get(
                NEWS_EVERYTHING_URL,
                params={
                    "q": topic,
                    "sortBy": "publishedAt",
                    "pageSize": limit,
                    "from": from_date,
                    "apiKey": api_key,
                },
            )
        res.raise_for_status()
        data = res.json()

    articles = data.get("articles", [])
    return [
        {
            "title": a.get("title") or "",
            "source": a.get("source", {}).get("name") or "",
            "url": a.get("url") or "",
            "published_at": a.get("publishedAt") or "",
        }
        for a in articles
        if a.get("title")
    ]
