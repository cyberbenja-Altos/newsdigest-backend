# Fuentes de noticias RSS gratuitas
NEWS_FEEDS = {
    "tecnologia": [
        {
            "name": "TechCrunch",
            "url": "https://techcrunch.com/feed/",
            "language": "en"
        },
        {
            "name": "The Verge",
            "url": "https://www.theverge.com/rss/index.xml",
            "language": "en"
        },
        {
            "name": "Wired",
            "url": "https://www.wired.com/feed/rss",
            "language": "en"
        }
    ],
    "general": [
        {
            "name": "BBC News",
            "url": "http://feeds.bbci.co.uk/news/rss.xml",
            "language": "en"
        },
        {
            "name": "Reuters",
            "url": "https://www.reutersagency.com/feed/",
            "language": "en"
        },
        {
            "name": "CNN",
            "url": "http://rss.cnn.com/rss/cnn_topstories.rss",
            "language": "en"
        }
    ],
    "negocios": [
        {
            "name": "Bloomberg",
            "url": "https://www.bloomberg.com/feed/podcast/etf-report.xml",
            "language": "en"
        }
    ],
    "español": [
        {
            "name": "El País",
            "url": "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/portada",
            "language": "es"
        },
        {
            "name": "BBC Mundo",
            "url": "http://feeds.bbci.co.uk/mundo/rss.xml",
            "language": "es"
        }
    ]
}

def get_all_feeds():
    """Retorna todas las fuentes en una lista plana"""
    all_feeds = []
    for category, feeds in NEWS_FEEDS.items():
        for feed in feeds:
            feed_copy = feed.copy()
            feed_copy["category"] = category
            all_feeds.append(feed_copy)
    return all_feeds

def get_feeds_by_category(category: str):
    """Retorna fuentes de una categoría específica"""
    return NEWS_FEEDS.get(category, [])