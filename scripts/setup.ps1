# Setup script for Agentic OCR system (Windows PowerShell)

# Set UTF-8 encoding to handle Unicode characters
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Agentic OCR - Setup Script (Windows)" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Install uv if not present
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "📦 Installing uv..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri "https://astral.sh/uv/install.ps1" -UseBasicParsing | Invoke-Expression
} else {
    Write-Host "✓ uv already installed" -ForegroundColor Green
}

# Create virtual environment
if (-not (Test-Path ".venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    uv venv .venv
} else {
    Write-Host "✓ Virtual environment exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "📦 Activating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
uv pip install -e .

# Create necessary directories
Write-Host "📁 Creating directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data\input" | Out-Null
New-Item -ItemType Directory -Force -Path "data\output" | Out-Null
New-Item -ItemType Directory -Force -Path "data\temp" | Out-Null
New-Item -ItemType Directory -Force -Path "models" | Out-Null
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# Copy environment file
if (-not (Test-Path ".env")) {
    Write-Host "📝 Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
} else {
    Write-Host "✓ .env file exists" -ForegroundColor Green
}

# Download models
Write-Host "📥 Downloading models..." -ForegroundColor Yellow
uv run python -m src.cli setup

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Activate virtual environment:" -ForegroundColor White
Write-Host "     .\.venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host ""
Write-Host "  2. Place PDF files in data\input\" -ForegroundColor White
Write-Host ""
Write-Host "  3. Run processing:" -ForegroundColor White
Write-Host "     uv run python -m src.cli batch data\input" -ForegroundColor Yellow
Write-Host ""
Write-Host "For help:" -ForegroundColor Cyan
Write-Host "  uv run python -m src.cli --help" -ForegroundColor Yellow
Write-Host ""

