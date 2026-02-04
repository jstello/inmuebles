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

# Install Python dependencies using uv
RUN uv sync --no-install-project --frozen

# Copy backend code
COPY backend/ ./backend/

# Copy Excel data file
COPY "Sorteo inmuebles Secuencial Asignados.xlsx" ./

# Copy built frontend
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Expose port
EXPOSE 8080

# Run FastAPI with uvicorn
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
