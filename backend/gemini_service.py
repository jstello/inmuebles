"""
Gemini AI service for natural language queries about reservations.
"""
import os
import google.generativeai as genai
from datetime import date

# Support both local dev and production imports
try:
    from data_service import get_reservations_summary, get_availability
except ImportError:
    from backend.data_service import get_reservations_summary, get_availability

# Helper to get API key
def get_api_key():
    return os.environ.get("GEMINI_API_KEY", "")

SYSTEM_PROMPT = """You are a helpful assistant for a property management system. 
You help users find information about property availability and reservations.

The properties managed are:
- SantaCruz (Santa Cruz)
- Cartagena
- Miravalle

When answering questions:
1. Be concise and friendly
2. If asked about availability, check the reservation data provided
3. Format dates in a readable way (e.g., "March 15, 2025")
4. If you don't have enough information, say so

Current date: {current_date}

{reservations_context}
"""


def init_gemini():
    """Initialize Gemini client."""
    api_key = get_api_key()
    if api_key:
        genai.configure(api_key=api_key)


def get_chat_response(user_message: str) -> str:
    """Get a response from Gemini for the user's question about reservations."""
    api_key = get_api_key()
    if not api_key:
        return "⚠️ Gemini API key not configured. Please set GEMINI_API_KEY environment variable."

    
    init_gemini()
    
    # Build context
    reservations_context = get_reservations_summary()
    current_date = date.today().strftime("%Y-%m-%d")
    
    system_content = SYSTEM_PROMPT.format(
        current_date=current_date,
        reservations_context=reservations_context
    )
    
    model = genai.GenerativeModel(model_name="gemini-2.5-flash")
    
    # Start chat with system context as the first message
    chat = model.start_chat(history=[
        {"role": "user", "parts": [system_content]},
        {"role": "model", "parts": ["Entendido. Estoy listo para ayudar con la gestión de inmuebles."]}
    ])
    
    response = chat.send_message(user_message)
    return response.text
