from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

print("🔍 Probando modelos directamente:\n")

MODELS = [
    'gemini-1.5-flash-latest',
    'gemini-1.5-flash',
    'gemini-1.5-pro-latest',
    'gemini-1.5-pro',
    'gemini-pro',
    'gemini-flash',
    'gemini-1.0-pro',
]

for model_name in MODELS:
    try:
        print(f"🧪 Probando: {model_name}")
        response = client.models.generate_content(
            model=model_name,
            contents="Di 'hola'"
        )
        print(f"✅ FUNCIONA: {model_name}")
        print(f"   Respuesta: {response.text[:50]}")
        print()
    except Exception as e:
        print(f"❌ Falló: {str(e)[:80]}...\n")