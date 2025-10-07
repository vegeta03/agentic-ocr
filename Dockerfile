# Multi-stage build for optimized production image
FROM python:3.11-slim AS builder

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    wget \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

WORKDIR /app

# Copy dependency files
COPY pyproject.toml ./

# Create virtual environment and install dependencies
RUN uv venv .venv && \
    . .venv/bin/activate && \
    uv pip install --no-cache -e .

# Production stage
FROM python:3.11-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    poppler-utils \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application code
COPY src /app/src
COPY pyproject.toml /app/
COPY .env.example /app/.env

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Create necessary directories
RUN mkdir -p /app/data/input /app/data/output /app/data/temp /app/models /app/logs

# Download models during build (optional - comment out if you want to download at runtime)
# RUN . /app/.venv/bin/activate && \
#     python -m src.cli setup

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Set resource limits (to be overridden by docker run or compose)
ENV MAX_WORKERS=8
ENV BATCH_SIZE=4
ENV CPU_CORES=16
ENV MEMORY_LIMIT_GB=60

# Default command
CMD ["/app/.venv/bin/python", "-m", "src.cli", "--help"]

