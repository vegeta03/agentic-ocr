#!/bin/bash
# Setup script for Agentic OCR system

set -e

# Set UTF-8 locale for proper character display
export LC_ALL=C.UTF-8 2>/dev/null || export LC_ALL=en_US.UTF-8 2>/dev/null || true
export LANG=C.UTF-8 2>/dev/null || export LANG=en_US.UTF-8 2>/dev/null || true

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}==========================================${NC}"
echo -e "${CYAN}Agentic OCR - Setup Script${NC}"
echo -e "${CYAN}==========================================${NC}"
echo ""

# Check if running on Windows (Git Bash/WSL)
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo -e "${YELLOW}⚠ Detected Windows. Some commands may need adjustment.${NC}"
fi

# Install uv if not present
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}📦 Installing uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
else
    echo -e "${GREEN}✓ uv already installed${NC}"
fi

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    uv venv .venv
else
    echo -e "${GREEN}✓ Virtual environment exists${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}📦 Activating virtual environment...${NC}"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

# Install dependencies
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
uv pip install -e .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Create necessary directories
echo -e "${YELLOW}📁 Creating directories...${NC}"
mkdir -p data/input data/output data/temp models logs
echo -e "${GREEN}✓ Directories created${NC}"

# Copy environment file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}📝 Creating .env file...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ .env file created${NC}"
    else
        echo -e "${RED}✗ .env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

# Download models
echo -e "${YELLOW}📥 Downloading models...${NC}"
if uv run python -m src.cli setup; then
    echo -e "${GREEN}✓ Models downloaded successfully${NC}"
else
    echo -e "${RED}✗ Failed to download models${NC}"
    echo -e "${YELLOW}You can manually download them later by running:${NC}"
    echo -e "${CYAN}  uv run python -m src.cli setup${NC}"
fi

echo ""
echo -e "${GREEN}==========================================${NC}"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo -e "${GREEN}==========================================${NC}"
echo ""
echo -e "${CYAN}Next steps:${NC}"
echo -e "  ${YELLOW}1.${NC} Activate virtual environment:"
echo -e "     ${CYAN}source .venv/bin/activate${NC}"
echo ""
echo -e "  ${YELLOW}2.${NC} Place PDF files in data/input/"
echo ""
echo -e "  ${YELLOW}3.${NC} Run processing:"
echo -e "     ${CYAN}uv run python -m src.cli batch data/input${NC}"
echo ""
echo -e "${CYAN}For help:${NC}"
echo -e "  ${CYAN}uv run python -m src.cli --help${NC}"
echo ""

