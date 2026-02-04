# Multi-stage build for React + FastAPI

# Stage 1: Build React frontend
FROM node:20-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Python backend with built frontend
FROM python:3.11-slim
WORKDIR /app

# Install uv for fast dependency management
RUN pip install --no-cache-dir uv

# Copy dependency configuration
COPY pyproject.toml uv.lock ./

# Create venv and install dependencies
RUN uv venv && uv sync --no-install-project --frozen

# Set PATH to use the virtual environment
ENV PATH="/app/.venv/bin:$PATH"

# Copy backend code
COPY backend/ ./backend/

# Copy Excel data file (use array syntax for filename with spaces)
COPY ["Sorteo inmuebles Secuencial Asignados.xlsx", "./"]

# Copy built frontend
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Expose port
EXPOSE 8080

# Environment variables (GEMINI_API_KEY should be set via Cloud Run secrets)
ENV PORT=8080

# Run FastAPI with uvicorn
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]

