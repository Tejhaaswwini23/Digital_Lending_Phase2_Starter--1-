"""Standalone Gemini connectivity test. Requires GEMINI_API_KEY in .env."""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")

client = genai.Client(api_key=api_key)
model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
response = client.models.generate_content(
    model=model,
    contents="Explain credit risk in one simple sentence for a beginner."
)
print("Gemini response:")
print(response.text or "No text was returned.")
