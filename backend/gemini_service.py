"""
Gemini AI service for natural language queries about reservations.
"""
import os
import google.generativeai as genai
from data_service import get_reservations_summary, get_availability
from datetime import date

# Configure Gemini
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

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
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)


def get_chat_response(user_message: str) -> str:
    """Get a response from Gemini for the user's question about reservations."""
    if not GEMINI_API_KEY:
        return "⚠️ Gemini API key not configured. Please set GEMINI_API_KEY environment variable."
    
    init_gemini()
    
    # Build context
    reservations_context = get_reservations_summary()
    current_date = date.today().strftime("%Y-%m-%d")
    
    system_content = SYSTEM_PROMPT.format(
        current_date=current_date,
        reservations_context=reservations_context
    )
    
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system_content
    )
    
    response = model.generate_content(user_message)
    return response.text
