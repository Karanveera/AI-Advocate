import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ No API key found in .env file")
    exit(1)

print(f"🔑 API Key found: {api_key[:10]}...")

genai.configure(api_key=api_key)

print("\n📋 Available models:")
try:
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"✅ {model.name}")
except Exception as e:
    print(f"❌ Error listing models: {e}")
    print("\n⚠️  This might mean your API key is invalid or expired.")
    print("🔄 Generate a new key at: https://aistudio.google.com/app/apikey")
