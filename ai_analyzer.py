import httpx
import os
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash-lite-preview-09-2025"  # ← Tu modelo disponible
API_VERSION = "v1beta"

print(f"🤖 Usando modelo: {MODEL_NAME}")


async def call_gemini(prompt: str) -> str:
    """Llama a Gemini usando el modelo correcto"""

    url = f"https://generativelanguage.googleapis.com/{API_VERSION}/models/{MODEL_NAME}:generateContent?key={API_KEY}"

    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }]
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)

            if response.status_code != 200:
                raise Exception(f"Error {response.status_code}: {response.text}")

            data = response.json()
            text = data['candidates'][0]['content']['parts'][0]['text']
            return text

    except Exception as e:
        raise Exception(f"Error llamando a Gemini: {str(e)}")


async def answer_question(question: str, articles: List[Dict]) -> Dict:
    """Responde preguntas sobre noticias"""

    context = "Noticias recientes:\n\n"
    for i, article in enumerate(articles[:5], 1):
        context += f"{i}. **{article['title']}** ({article['source']})\n"
        context += f"   {article['description']}\n\n"

    prompt = f"""Eres un asistente experto en análisis de noticias.

{context}

Pregunta del usuario: {question}

Responde basándote ÚNICAMENTE en los artículos proporcionados. Si la información no está disponible, indícalo.
Responde en español de forma clara y concisa."""

    try:
        print(f"🤖 Preguntando a Gemini ({MODEL_NAME})...")
        answer = await call_gemini(prompt)
        print(f"✅ Respuesta recibida")

        return {
            "success": True,
            "answer": answer,
            "sources_used": len(articles),
            "question": question
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        return {
            "success": False,
            "error": str(e),
            "answer": "Error al procesar tu pregunta.",
            "question": question
        }


async def compare_articles(articles: List[Dict]) -> Dict:
    """Compara artículos"""

    if len(articles) < 2:
        return {"success": False, "error": "Se necesitan mínimo 2 artículos"}

    articles_text = ""
    for i, article in enumerate(articles[:5], 1):
        articles_text += f"\n--- Artículo {i} ({article['source']}) ---\n"
        articles_text += f"Título: {article['title']}\n"
        articles_text += f"Contenido: {article['description']}\n"

    prompt = f"""Analiza y compara los siguientes artículos de noticias:

{articles_text}

Proporciona:
1. **Tema Principal**: ¿De qué trata?
2. **Perspectivas Diferentes**: Diferencias entre fuentes
3. **Hechos Comunes**: Información compartida
4. **Sesgos Potenciales**: ¿Hay sesgos?
5. **Resumen Neutral**: Resumen objetivo

Responde en español de forma estructurada."""

    try:
        print(f"🤖 Comparando {len(articles)} artículos...")
        analysis = await call_gemini(prompt)
        print(f"✅ Comparación completada")

        return {
            "success": True,
            "analysis": analysis,
            "articles_compared": len(articles),
            "sources": [a['source'] for a in articles]
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        return {
            "success": False,
            "error": str(e),
            "analysis": "Error al comparar artículos."
        }


async def summarize_news(articles: List[Dict]) -> Dict:
    """Resume noticias"""

    titles = "\n".join([f"- {a['title']} ({a['source']})" for a in articles[:10]])

    prompt = f"""Genera un resumen de las noticias más importantes:

{titles}

Proporciona:
1. 3-5 temas principales
2. Breve descripción de cada tema
3. Por qué son importantes

Responde en español de forma clara y concisa."""

    try:
        print(f"🤖 Generando resumen de {len(articles)} artículos...")
        summary = await call_gemini(prompt)
        print(f"✅ Resumen completado")

        return {
            "success": True,
            "summary": summary,
            "articles_analyzed": len(articles)
        }
    except Exception as e:
        print(f"❌ Error: {e}")
        return {
            "success": False,
            "error": str(e),
            "summary": "Error al generar resumen."
        }