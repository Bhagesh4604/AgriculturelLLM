import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("Error: GOOGLE_API_KEY not found in .env")
    exit(1)

try:
    genai.configure(api_key=api_key)
    print("Authenticated successfully. Listing models...")
    
    found = False
    with open("models.txt", "w") as f:
        f.write("Available Embedding Models:\n")
        for m in genai.list_models():
            if 'embedContent' in m.supported_generation_methods:
                f.write(f"- {m.name}\n")
                
        f.write("\nAvailable Generation Models:\n")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                f.write(f"- {m.name}\n")
    print("Models written to models.txt")

except Exception as e:
    print(f"Error: {e}")
