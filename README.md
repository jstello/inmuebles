# Inmuebles Property Management System

Modern property management system with FastAPI backend, React frontend, and Gemini AI integration.

## Features

- Property reservation calendar
- Availability checking
- Natural language queries via Gemini AI
- Multi-property management (SantaCruz, Cartagena, Miravalle)

## Development

### Backend Setup

The backend uses [uv](https://github.com/astral-sh/uv) for fast dependency management.

**Install dependencies:**
```bash
uv sync --no-install-project
```

**Run the FastAPI server locally:**
```bash
uvicorn backend.main:app --reload
```

**Update dependencies:**
Edit `pyproject.toml` and run `uv sync --no-install-project`.

**Generate `requirements.txt` (for compatibility):**
```bash
uv pip compile pyproject.toml -o backend/requirements.txt
```

### Frontend Setup

See `frontend/README.md` for details.

### Docker Build

The Dockerfile uses `uv` for dependency installation:

```dockerfile
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock ./
RUN uv sync --no-install-project --frozen
```

Build the image:
```bash
docker build -t inmuebles .
```# Inmuebles App - System Architecture & Workflows

## High-Level Architecture
This diagram illustrates how the different components of the Inmuebles application interact with each other in the production environment.

```mermaid
graph TD
    User((User))
    
    subgraph "Frontend Layer (Firebase Hosting)"
        URL[inmuebles-casa.web.app]
        React[React SPA]
        Assets[Static Assets]
    end
    
    subgraph "Backend Layer (Google Cloud Run)"
        API[FastAPI Backend]
        Auth[Auth Verification]
        Gemini[Gemini Logic]
        history[Chat History Handler]
    end
    
    subgraph "External Services"
        FirebaseAuth[Firebase Auth]
        GoogleGemini[Google Gemini API]
        Excel[Excel File Data]
    end

    User -->|HTTPS| URL
    URL --> React
    React -->|/api/*| API
    
    React -->|Auth| FirebaseAuth
    API -->|Verify| FirebaseAuth
    
    API -->|Chat Request| Gemini
    Gemini -->|Read| Excel
    Gemini -->|Prompt| GoogleGemini
```

## Authentication & Chat Context Flow
How the application handles user identity and passes it to the AI for personalized responses.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as React App
    participant Auth as Firebase Auth
    participant Backend as FastAPI
    participant LLM as Gemini API

    User->>Frontend: Login with Google
    Frontend->>Auth: Authenticate
    Auth-->>Frontend: User Object (Email/Name)

    User->>Frontend: "¿Cuándo me toca?"
    
    Note over Frontend: Frontend bundles:<br/>1. Message<br/>2. User Email/Name<br/>3. Chat History
    
    Frontend->>Backend: POST /api/chat
    
    Backend->>Backend: Map Email -> Family Group (e.g., DC)
    Backend->>Backend: Build System Prompt with:<br/>- Family Context<br/>- Calendar Data<br/>- User Info
    
    Backend->>LLM: Send Context + History + Question
    LLM-->>Backend: Personalized Answer
    Backend-->>Frontend: Response
    Frontend-->>User: Display Answer
```

## Deployment Workflow
The frontend and backend are deployed separately. This allows for fast UI updates without rebuilding the backend container.

```mermaid
graph LR
    subgraph "Frontend Deployment"
        A[Edit React Code] --> B[npm run build]
        B --> C[firebase deploy --only hosting]
        C --> D{Live on Firebase}
    end

    subgraph "Backend Deployment"
        X[Edit Python Code] --> Y[gcloud run deploy]
        Y --> Z{Live on Cloud Run}
    end
    
    style C fill:#f9f,stroke:#333
    style Y fill:#bbf,stroke:#333
```

## Cheat Sheet: Deployment Commands

### 1. Deploy Frontend (UI Changes)
Use this when you update React components, CSS, or images.
```bash
# Build the production assets
cd frontend && npm run build

# Deploy to Firebase Hosting
npx firebase-tools deploy --only hosting
```
*   **Result:** Updates `inmuebles-casa.web.app`

### 2. Deploy Backend (Logic Changes)
Use this when you update `main.py`, `gemini_service.py`, or the Excel file.
```bash
# Deploy to Cloud Run (from root directory)
gcloud run deploy inmuebles \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets "GEMINI_API_KEY=gemini-api-key:latest"
```
*   **Result:** Updates the API running on `inmuebles-XXXX.run.app` (which Firebase proxies to)
*   **Security:** Cloud Run must be reachable by Firebase Hosting rewrites, but every `/api/*` route verifies a Firebase ID token before returning data.

### 3. Updating Family Mappings
To add new family members, edit `backend/gemini_service.py`:
```python
EMAIL_TO_FAMILY = {
    "jstello@gmail.com": "DC",
    "new.member@gmail.com": "RC", # Add new mapping here
}
```
*   **Action Required:** Redeploy Backend (Command #2)
