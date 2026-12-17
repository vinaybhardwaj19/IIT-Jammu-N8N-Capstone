# Multi-Stage / Optimized Python 3.12 Production Container
# Service: SalesFlow AI — CRM & Sales Automation Platform
# Course : IIT Jammu Summer School 2026 | Vinay Bhardwaj

FROM python:3.12-slim

# System dependencies for SQLite, networking, and SSL certificates
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    ca-certificates \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Ensure unbuffered python output and UTF-8 encoding
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONIOENCODING=utf-8 \
    PORT=7860 \
    WEB_CONCURRENCY=1

# Copy dependency definition
COPY requirements.txt .

# Install dependencies with caching disabled for lean layer size
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source repository
COPY . .

# Initialize clean SQLite WAL schema and drop privileges to non-root user
RUN python -c "import sys; sys.path.insert(0, 'Tab2_SalesAI_Agents/src'); from tools.crm_database import init_database; init_database()" && \
    groupadd --system appuser && \
    useradd --system --gid appuser --create-home --home-dir /home/appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

# Expose production Gradio & FastAPI unified port
EXPOSE 7860

# Healthcheck probe pointing to FastAPI health endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT:-7860}/health || exit 1

# Launch production server with multi-worker concurrency
CMD ["python", "app.py"]
