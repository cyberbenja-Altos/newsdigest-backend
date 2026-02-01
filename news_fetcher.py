import feedparser
from datetime import datetime
from typing import List, Dict
import httpx
from news_sources import get_all_feeds, get_feeds_by_category


async def fetch_feed(feed_url: str, source_name: str) -> List[Dict]:
    """Obtiene artículos de un feed RSS"""
    try:
        print(f"🔍 Fetching {source_name} from {feed_url}")

        # Usar httpx para requests asíncronos
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(feed_url)

        print(f"✅ {source_name}: Status {response.status_code}")

        feed = feedparser.parse(response.text)

        if not feed.entries:
            print(f"⚠️  {source_name}: No entries found")
            return []

        articles = []
        for entry in feed.entries[:10]:  # Máximo 10 artículos por fuente
            article = {
                "title": entry.get("title", "Sin título"),
                "description": entry.get("summary", entry.get("description", ""))[:300],
                "url": entry.get("link", ""),
                "source": source_name,
                "published": entry.get("published", str(datetime.now())),
                "id": entry.get("id", entry.get("link", ""))
            }
            articles.append(article)

        print(f"✅ {source_name}: {len(articles)} articles fetched")
        return articles

    except Exception as e:
        print(f"❌ Error fetching {source_name}: {e}")
        return []


async def fetch_all_news(category: str = None) -> List[Dict]:
    """Obtiene noticias de todas las fuentes o de una categoría"""
    print(f"\n📰 Fetching news - Category: {category or 'ALL'}")

    if category:
        feeds = get_feeds_by_category(category)
    else:
        feeds = get_all_feeds()

    print(f"📊 Total feeds to fetch: {len(feeds)}")

    all_articles = []

    # Fetch de todas las fuentes
    for feed_info in feeds:
        articles = await fetch_feed(feed_info["url"], feed_info["name"])
        # Agregar metadata de categoría
        for article in articles:
            article["category"] = feed_info.get("category", "general")
            article["language"] = feed_info.get("language", "en")
        all_articles.extend(articles)

    # Ordenar por fecha (más recientes primero)
    all_articles.sort(key=lambda x: x.get("published", ""), reverse=True)

    print(f"✅ Total articles fetched: {len(all_articles)}\n")

    return all_articles


async def search_news(query: str, category: str = None) -> List[Dict]:
    """Busca noticias que contengan el query en título o descripción"""
    print(f"🔎 Searching for: '{query}' in category: {category or 'ALL'}")

    all_news = await fetch_all_news(category)
    query_lower = query.lower()

    filtered = [
        article for article in all_news
        if query_lower in article["title"].lower()
           or query_lower in article["description"].lower()
    ]

    print(f"✅ Found {len(filtered)} articles matching '{query}'")

    return filtered

