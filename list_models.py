import httpx
import os
from dotenv import load_dotenv
import json

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


async def list_models():
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"

    async with httpx.AsyncClient() as client:
        response = await client.get(url)

        if response.status_code == 200:
            data = response.json()
            print("🔍 Modelos disponibles para tu API key:\n")

            for model in data.get('models', []):
                name = model.get('name', '')
                methods = model.get('supportedGenerationMethods', [])

                if 'generateContent' in methods:
                    print(f"✅ {name}")
                    print(f"   Métodos: {methods}\n")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)


import asyncio

asyncio.run(list_models())