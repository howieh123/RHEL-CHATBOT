import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

candidates = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-flash-latest",
    "gemini-2.0-flash-001",
    "gemini-1.5-pro"
]

print("Testing model access...")
for name in candidates:
    try:
        model = genai.get_model(f"models/{name}")
        print(f"[OK] models/{name} is valid.")
    except Exception as e:
        print(f"[FAIL] models/{name}: {e}")
