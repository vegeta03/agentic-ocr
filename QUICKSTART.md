# Quick Start Guide

Get up and running with Agentic OCR in under 5 minutes!

## Prerequisites

- Python 3.11+
- 8GB+ RAM (16GB recommended)
- 5GB free disk space

## Installation

### Windows (PowerShell)

```powershell
# Run setup script
.\setup.ps1
```

### Linux/Mac

```bash
# Make script executable
chmod +x setup.sh

# Run setup
./setup.sh
```

### Manual Setup

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -e .

# Download models
uv run python -m src.cli setup
```

## First Conversion

### Single PDF

```bash
# Place a PDF file in data/input/
# Then run:
uv run python -m src.cli process data/input/your-file.pdf
```

Output will be in `data/output/your-file/`

### Multiple PDFs

```bash
# Place multiple PDFs in data/input/
# Then run:
uv run python -m src.cli batch data/input
```

## Docker Quick Start

```bash
# Build
docker-compose build

# Place PDFs in data/input/

# Run
docker-compose up
```

## Expected Output

For each PDF, you'll get:
- `filename.md` - Markdown version
- `filename.html` - HTML version

Both formats preserve:
- Document structure
- Tables and layouts
- Text formatting
- Page breaks

## Performance Tips

### For Fast Processing (Small PDFs)

```bash
MAX_WORKERS=12 uv run python -m src.cli batch data/input
```

### For Large PDFs (High Memory Usage)

```bash
MAX_WORKERS=4 BATCH_SIZE=2 uv run python -m src.cli batch data/input
```

### GitHub Codespaces (16-core, 64GB)

```bash
MAX_WORKERS=14 BATCH_SIZE=6 uv run python -m src.cli batch data/input
```

## Troubleshooting

### "Model not found"

```bash
uv run python -m src.cli setup --force
```

### "Out of memory"

Reduce workers:
```bash
MAX_WORKERS=2 uv run python -m src.cli batch data/input
```

### "Permission denied" (Linux/Mac)

```bash
chmod +x llamafile
```

### Windows Antivirus Blocking

Add exception for:
- `.venv/` directory
- `llamafile.exe`
- `models/` directory

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Explore CLI options: `uv run python -m src.cli --help`

## Support

Having issues? Check:
1. [README.md](README.md) - Full documentation
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Technical architecture
3. GitHub Issues - Report bugs or ask questions

## What's Happening Under the Hood?

```
1. PDF Analysis
   ↓
2. Document Processing (IBM Docling + granite-docling-258M)
   ↓
3. Layout Recognition (Tables, Text, Images)
   ↓
4. Export (Markdown + HTML)
```

Each step is managed by a LangGraph workflow for reliability and error handling.

## Example Output

**Input PDF**: Scientific paper with tables and diagrams

**Output Markdown**: Preserves all formatting, tables as Markdown tables

**Output HTML**: Browser-viewable with CSS styling

## Performance Expectations

| PDF Size | Pages | Processing Time (8 workers) |
|----------|-------|---------------------------|
| Small    | 1-5   | 5-15 seconds             |
| Medium   | 5-20  | 30-90 seconds            |
| Large    | 20+   | 2-5 minutes              |

*Times vary based on complexity and system specs*

## Ready to Process?

```bash
# Place your PDFs in data/input/
ls data/input/

# Process them all
uv run python -m src.cli batch data/input

# Check results
ls data/output/
```

Enjoy lossless PDF conversion! 🚀

