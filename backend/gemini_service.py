"""
Gemini AI service for natural language queries about reservations.
"""

import os
from datetime import date

# Support both local dev and production imports
try:
    from data_service import get_availability, get_reservations_summary
except ImportError:
    from backend.data_service import get_availability, get_reservations_summary


# Helper to get API key
def get_api_key():
    return os.environ.get("GEMINI_API_KEY", "")


def get_genai():
    import google.generativeai as genai

    return genai


# Family profile mapping - maps reservation codes to family info
FAMILY_PROFILES = {
    "DC": {
        "name": "Dodo",
        "description": "Madre de Juan Sebastian y Maria Camila. Hermana Cano.",
        "members": ["Juan Sebastian", "Maria Camila"],
    },
    "Turritop": {
        "name": "German (Luli)",
        "description": "Hermano Cano.",
        "members": ["German", "Luli"],
    },
    "RC": {
        "name": "Grupo RC - Familia de Ricardo Cano",
        "description": "Grupo familiar de los hijos de Ricardo Cano (fallecido). Viven en Ibagué cerca de Santa Cruz.",
        "members": ["Felipe", "Andrés", "Laura"],
    },
    "AMC": {
        "name": "Ana María Cano",
        "description": "Hermana Cano.",
        "members": ["Ana María"],
    },
    "Minka": {
        "name": "Grupo Minka - Familia de Tato",
        "description": "Grupo familiar de Carlos Gustavo (Tato). Hermano Cano.",
        "members": ["Tato", "Jose Mauricio", "Maria Paula"],
    },
    "Chali": {"name": "Chali", "description": "Miembro de la familia.", "members": []},
}

# Email to family code mapping - add emails as family members register
EMAIL_TO_FAMILY = {
    "jstello@gmail.com": "DC",  # Juan Sebastian es hijo de Dodo (DC)
    # Add more email mappings as needed
}

SYSTEM_PROMPT = """You are a helpful assistant for a property management system used by the Cano family.
You help family members find information about property availability and reservations.

The properties managed are:
- SantaCruz (Santa Cruz) - Located in Ibagué
- Cartagena
- Miravalle

FAMILY CONTEXT:
The Cano siblings are: Dodo (DC), German/Luli (Turritop), Ricardo (deceased, his children are RC), Ana María (AMC), and Tato (Minka).
Each sibling group has assigned times at the properties.

Family groups and their reservation codes:
{family_context}

{user_context}

When answering questions:
1. Be warm, friendly and personal - you're helping family members
2. If asked about "my" reservations or "when is my turn", look up the user's family group
3. Format dates in Spanish (e.g., "15 de marzo de 2025")
4. If you don't know which family group someone belongs to, ask them
5. Be concise but helpful

Current date: {current_date}

RESERVATION DATA:
{reservations_context}
"""


def init_gemini():
    """Initialize Gemini client."""
    api_key = get_api_key()
    if api_key:
        genai = get_genai()
        genai.configure(api_key=api_key)


def get_user_context(user_email: str | None, user_name: str | None) -> str:
    """Build user context string for the prompt."""
    if not user_email:
        return "CURRENT USER: Unknown (not logged in)"

    family_code = EMAIL_TO_FAMILY.get(user_email)
    if family_code and family_code in FAMILY_PROFILES:
        family = FAMILY_PROFILES[family_code]
        return f"""CURRENT USER: {user_name or user_email}
Email: {user_email}
Family Group: {family['name']} (code: {family_code})
Family Description: {family['description']}
When they ask about "my" reservations, look for reservations with code "{family_code}"."""
    else:
        # Try to help AI guess based on name
        return f"""CURRENT USER: {user_name or user_email}
Email: {user_email}
Family Group: NOT YET MAPPED - Try to identify them based on their name or email:
- If name contains "Juan Sebastian" or "Maria Camila" → likely DC (Dodo's children)
- If name contains "Felipe", "Andrés", or "Laura" → likely RC (Ricardo's children)
- If name contains "Jose Mauricio" or "Maria Paula" → likely Minka (Tato's children)
- If name contains "Ana María" → likely AMC
- If name contains "German" or "Luli" → likely Turritop
- If name contains "Dodo" or "Carlos Gustavo" or "Tato" → the siblings themselves

If you can make a reasonable guess, use that group. If unsure, warmly ask them which family group (DC, Turritop, RC, AMC, or Minka) they belong to."""


def get_family_context() -> str:
    """Build family context string for the prompt."""
    lines = []
    for code, info in FAMILY_PROFILES.items():
        members = ", ".join(info["members"]) if info["members"] else "N/A"
        lines.append(
            f"- {code}: {info['name']} - {info['description']} Members: {members}"
        )
    return "\n".join(lines)


def get_chat_response(
    user_message: str,
    user_email: str | None = None,
    user_name: str | None = None,
    history: list[dict] | None = None,
) -> str:
    """Get a response from Gemini for the user's question about reservations."""
    api_key = get_api_key()
    if not api_key:
        return "⚠️ Gemini API key not configured. Please set GEMINI_API_KEY environment variable."

    init_gemini()

    # Build context (only needed once at start of conversation)
    reservations_context = get_reservations_summary()
    current_date = date.today().strftime("%Y-%m-%d")
    user_context = get_user_context(user_email, user_name)
    family_context = get_family_context()

    system_content = SYSTEM_PROMPT.format(
        current_date=current_date,
        reservations_context=reservations_context,
        user_context=user_context,
        family_context=family_context,
    )

    genai = get_genai()
    model = genai.GenerativeModel(model_name="gemini-2.0-flash")

    # Build chat history: system context + previous conversation
    chat_history = [
        {"role": "user", "parts": [system_content]},
        {
            "role": "model",
            "parts": [
                "Entendido. Estoy listo para ayudar a la familia Cano con la gestión de inmuebles."
            ],
        },
    ]

    # Add previous conversation turns (no system context duplication)
    if history:
        for msg in history:
            chat_history.append({"role": msg["role"], "parts": [msg["content"]]})

    chat = model.start_chat(history=chat_history)

    response = chat.send_message(user_message)
    return response.text
