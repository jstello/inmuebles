
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
print(f"Key found: {api_key[:10]}...")

genai.configure(api_key=api_key)

try:
    print("Testing with system_instruction...")
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction="You are a helpful assistant."
    )
    response = model.generate_content("Hi")
    print(f"Response: {response.text}")
except TypeError as e:
    print(f"TypeError: {e}")
except Exception as e:
    print(f"General Error: {e}")
