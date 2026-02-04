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
```