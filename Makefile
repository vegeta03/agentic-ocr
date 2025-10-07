.PHONY: help install setup test lint format clean docker-build docker-run

help:
	@echo "Agentic OCR - Makefile Commands"
	@echo "================================"
	@echo "install      - Install dependencies with uv"
	@echo "setup        - Download models and setup environment"
	@echo "test         - Run tests (when implemented)"
	@echo "lint         - Run linters"
	@echo "format       - Format code with black"
	@echo "clean        - Clean temporary files"
	@echo "docker-build - Build Docker image"
	@echo "docker-run   - Run Docker container"
	@echo "process      - Process a single PDF (set PDF=path/to/file.pdf)"
	@echo "batch        - Batch process PDFs in data/input"

install:
	@echo "Installing dependencies..."
	uv venv .venv || true
	. .venv/bin/activate && uv pip install -e .

setup: install
	@echo "Setting up environment..."
	mkdir -p data/input data/output data/temp models logs
	cp -n .env.example .env || true
	. .venv/bin/activate && uv run python -m src.cli setup

test:
	@echo "Running tests..."
	. .venv/bin/activate && pytest tests/ -v

lint:
	@echo "Running linters..."
	. .venv/bin/activate && ruff check src/
	. .venv/bin/activate && mypy src/

format:
	@echo "Formatting code..."
	. .venv/bin/activate && black src/
	. .venv/bin/activate && ruff check --fix src/

clean:
	@echo "Cleaning temporary files..."
	rm -rf .venv/
	rm -rf src/__pycache__/
	rm -rf **/__pycache__/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf data/temp/*
	rm -rf logs/*.log
	find . -type f -name "*.pyc" -delete

docker-build:
	@echo "Building Docker image..."
	docker build -t agentic-ocr:latest .

docker-run:
	@echo "Running Docker container..."
	docker-compose up

process:
	@echo "Processing PDF: $(PDF)"
	. .venv/bin/activate && uv run python -m src.cli process $(PDF)

batch:
	@echo "Batch processing PDFs..."
	. .venv/bin/activate && uv run python -m src.cli batch data/input

serve:
	@echo "Starting Llamafile server..."
	. .venv/bin/activate && uv run python -m src.cli serve

