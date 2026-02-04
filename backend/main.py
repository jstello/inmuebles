"""
FastAPI backend for Inmuebles property management.
"""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from datetime import date
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Support both local dev (python main.py) and production (uvicorn backend.main:app)
try:
    from data_service import get_all_reservations, get_availability
    from gemini_service import get_chat_response
except ImportError:
    from backend.data_service import get_all_reservations, get_availability
    from backend.gemini_service import get_chat_response

app = FastAPI(title="Inmuebles API", version="1.0.0")

# CORS for development and production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Will be served from same origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    user_email: str | None = None
    user_name: str | None = None
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    response: str


# API Routes
@app.get("/api/reservations")
def list_reservations():
    """Get all reservations as calendar events."""
    return get_all_reservations()


@app.get("/api/availability")
def check_availability(target_date: date = Query(default=None)):
    """Get availability status for a specific date."""
    if target_date is None:
        target_date = date.today()
    return get_availability(target_date)


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Chat with Gemini AI about reservations."""
    # Convert history to list of dicts for Gemini
    history = [{"role": msg.role, "content": msg.content} for msg in request.history]
    
    response = get_chat_response(
        request.message,
        user_email=request.user_email,
        user_name=request.user_name,
        history=history
    )
    return ChatResponse(response=response)


# Serve React static files in production
STATIC_DIR = Path(__file__).parent.parent / "frontend" / "dist"

if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")
    
    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        """Serve React SPA for all non-API routes."""
        file_path = STATIC_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(STATIC_DIR / "index.html")
