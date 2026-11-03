"""
FastAPI backend for Inmuebles property management.
"""

import os
from datetime import date
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Support both local dev (python main.py) and production (uvicorn backend.main:app)
try:
    from auth import AuthenticatedUser, require_firebase_user
    from data_service import get_all_reservations, get_availability
    from gemini_service import get_chat_response
except ImportError:
    from backend.auth import AuthenticatedUser, require_firebase_user
    from backend.data_service import get_all_reservations, get_availability
    from backend.gemini_service import get_chat_response


def is_production() -> bool:
    return (
        bool(os.environ.get("K_SERVICE"))
        or os.environ.get("ENVIRONMENT") == "production"
    )


def get_allowed_origins() -> list[str]:
    configured = os.environ.get("ALLOWED_ORIGINS")
    if configured:
        return [origin.strip() for origin in configured.split(",") if origin.strip()]

    return [
        "https://inmuebles-casa.web.app",
        "https://inmuebles-casa.firebaseapp.com",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


app = FastAPI(
    title="Inmuebles API",
    version="1.0.0",
    docs_url=None if is_production() else "/docs",
    redoc_url=None if is_production() else "/redoc",
    openapi_url=None if is_production() else "/openapi.json",
)

# CORS for development and production
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    response: str


if is_production():

    @app.get("/docs", include_in_schema=False)
    @app.get("/redoc", include_in_schema=False)
    @app.get("/openapi.json", include_in_schema=False)
    def disabled_api_docs():
        raise HTTPException(status_code=404, detail="Not found")


# API Routes
@app.get("/api/reservations")
def list_reservations(_: AuthenticatedUser = Depends(require_firebase_user)):
    """Get all reservations as calendar events."""
    return get_all_reservations()


@app.get("/api/availability")
def check_availability(
    target_date: date = Query(default=None),
    _: AuthenticatedUser = Depends(require_firebase_user),
):
    """Get availability status for a specific date."""
    if target_date is None:
        target_date = date.today()
    return get_availability(target_date)


@app.post("/api/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    current_user: AuthenticatedUser = Depends(require_firebase_user),
):
    """Chat with Gemini AI about reservations."""
    # Convert history to list of dicts for Gemini
    history = [{"role": msg.role, "content": msg.content} for msg in request.history]

    response = get_chat_response(
        request.message,
        user_email=current_user.email,
        user_name=current_user.name,
        history=history,
    )
    return ChatResponse(response=response)


@app.api_route(
    "/api/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    include_in_schema=False,
)
def api_not_found(
    full_path: str,
    _: AuthenticatedUser = Depends(require_firebase_user),
):
    raise HTTPException(status_code=404, detail="Not found")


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
