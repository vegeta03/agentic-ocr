# Development container optimized for GitHub Codespaces
FROM mcr.microsoft.com/devcontainers/python:3.11

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    wget \
    git \
    poppler-utils \
    htop \
    vim \
    && rm -rf /var/lib/apt/lists/*

# Install uv as root
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
RUN mv /root/.cargo/bin/uv /usr/local/bin/

# Create workspace directories
RUN mkdir -p /workspace/data/input /workspace/data/output /workspace/data/temp /workspace/models /workspace/logs

# Set permissions
RUN chown -R vscode:vscode /workspace

# Switch to vscode user
USER vscode

# Set working directory
WORKDIR /workspace

# Install Python development tools
RUN pip install --user --no-cache-dir \
    ipython \
    jupyterlab

# Environment variables
ENV PATH="/home/vscode/.local/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/workspace

# Default command
CMD ["/bin/bash"]

