from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from news_fetcher import fetch_all_news, search_news
from news_sources import NEWS_FEEDS
from ai_analyzer import answer_question, compare_articles, summarize_news

# Cargar variables de entorno
load_dotenv()

# Crear la aplicación FastAPI
app = FastAPI(
    title="NewsDigest AI",
    description="Agrega noticias y responde preguntas con IA",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Endpoint de prueba
@app.get("/")
async def root():
    return {
        "message": "¡NewsDigest AI está funcionando! 🚀",
        "status": "online",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "news": "/news",
            "search": "/news/search",
            "categories": "/categories"
        }
    }

@app.get("/health")
async def health_check():
    gemini_configured = bool(os.getenv("GEMINI_API_KEY"))
    return {
        "status": "healthy",
        "gemini_api": "configured" if gemini_configured else "missing"
    }

@app.get("/categories")
async def get_categories():
    """Retorna las categorías disponibles"""
    return {
        "categories": list(NEWS_FEEDS.keys()),
        "total_sources": sum(len(feeds) for feeds in NEWS_FEEDS.values())
    }

@app.get("/news")
async def get_news(
    category: str = Query(None, description="Categoría de noticias (tecnologia, general, negocios, español)"),
    limit: int = Query(20, description="Número máximo de artículos")
):
    """Obtiene las últimas noticias"""
    articles = await fetch_all_news(category)
    return {
        "total": len(articles),
        "articles": articles[:limit]
    }

@app.get("/news/search")
async def search_news_endpoint(
    q: str = Query(..., description="Término de búsqueda"),
    category: str = Query(None, description="Categoría a buscar")
):
    """Busca noticias por término"""
    results = await search_news(q, category)
    return {
        "query": q,
        "total": len(results),
        "articles": results
    }


@app.post("/ask")


async def ask_question(
        question: str = Query(..., description="Pregunta sobre las noticias"),
        category: str = Query(None, description="Categoría de noticias a buscar"),
        search_term: str = Query(None, description="Término específico para filtrar noticias")
):
    """Responde preguntas sobre noticias usando IA"""

    # Obtener artículos relevantes
    if search_term:
        articles = await search_news(search_term, category)
    else:
        articles = await fetch_all_news(category)

    if not articles:
        return {
            "success": False,
            "error": "No se encontraron artículos relevantes"
        }

    # Usar IA para responder
    result = await answer_question(question, articles[:10])
    result["articles_available"] = len(articles)

    return result


@app.post("/compare")
async def compare_news(
        search_term: str = Query(..., description="Término para buscar artículos a comparar"),
        category: str = Query(None, description="Categoría")
):
    """Compara diferentes versiones de la misma noticia"""

    # Buscar artículos sobre el tema
    articles = await search_news(search_term, category)

    if len(articles) < 2:
        return {
            "success": False,
            "error": f"Solo se encontraron {len(articles)} artículo(s). Se necesitan al menos 2 para comparar.",
            "suggestion": "Intenta con un término de búsqueda más general"
        }

    # Comparar con IA
    result = await compare_articles(articles)
    result["articles"] = articles[:5]  # Incluir los artículos comparados

    return result


@app.get("/summary")
async def get_summary(
        category: str = Query(None, description="Categoría de noticias")
):
    """Genera un resumen inteligente de las noticias del día"""

    articles = await fetch_all_news(category)

    if not articles:
        return {
            "success": False,
            "error": "No se encontraron artículos"
        }

    result = await summarize_news(articles)

    return result


# Para correr la app
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)