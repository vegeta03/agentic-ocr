# Getting Started with Agentic OCR

Welcome to Agentic OCR! This guide will help you get up and running quickly.

## What You'll Need

- **Python 3.11+**
- **8GB+ RAM** (16GB recommended)
- **5GB free disk space**
- **Internet connection** (for initial setup)

## Step 1: Clone or Download

If using Git:

```bash
git clone <repository-url>
cd agentic-ocr-3
```

## Step 2: Run Setup

### On Windows

Open PowerShell and run:

```powershell
.\setup.ps1
```

### On Linux/Mac

Open terminal and run:

```bash
chmod +x setup.sh
./setup.sh
```

This will:

- ✅ Install `uv` (Python package manager)
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Download the granite-docling-258M model (316MB)
- ✅ Download Llamafile
- ✅ Create necessary directories

**Time Required**: 5-10 minutes (depending on internet speed)

## Step 3: Prepare Your PDFs

Place your PDF files in the `data/input/` directory:

```bash
# Windows
copy your-file.pdf data\input\

# Linux/Mac
cp your-file.pdf data/input/
```

## Step 4: Convert PDFs

### Option A: Batch Process All PDFs

```bash
# Windows
uv run python -m src.cli batch data\input

# Linux/Mac
uv run python -m src.cli batch data/input
```

### Option B: Process Single PDF

```bash
# Windows
uv run python -m src.cli process data\input\your-file.pdf

# Linux/Mac
uv run python -m src.cli process data/input/your-file.pdf
```

## Step 5: View Results

Your converted files will be in `data/output/`:

```bash
data/output/
└── your-file/
    ├── your-file.md    # Markdown version
    └── your-file.html  # HTML version
```

## What's Next?

### Optimize Performance

For faster processing on multi-core systems:

```bash
# Use more workers (adjust based on your CPU)
MAX_WORKERS=8 uv run python -m src.cli batch data/input
```

### Use Docker (Alternative)

If you prefer Docker:

```bash
# Build and run
docker-compose up

# View logs
docker-compose logs -f
```

### Explore CLI Options

```bash
# See all available commands
uv run python -m src.cli --help

# Command-specific help
uv run python -m src.cli batch --help
```

## Common Issues

### "Model not found"

Run setup again:

```bash
uv run python -m src.cli setup --force
```

### "Out of memory"

Reduce workers:

```bash
MAX_WORKERS=2 uv run python -m src.cli batch data/input
```

### "Permission denied" (Linux/Mac)

Make Llamafile executable:

```bash
chmod +x llamafile
```

### Antivirus Blocking (Windows)

Add exceptions for:

- `.venv` folder
- `llamafile.exe`
- `models` folder

## Configuration

Customize behavior by editing `.env`:

```bash
# Number of parallel workers
MAX_WORKERS=8

# Output quality
DPI=300

# Output formats
OUTPUT_MARKDOWN=true
OUTPUT_HTML=true
```

## Learn More

- **README.md** - Complete documentation
- **QUICKSTART.md** - 5-minute quick start
- **ARCHITECTURE.md** - Technical details
- **DEPLOYMENT.md** - Production deployment

## Example Workflow

```bash
# 1. Activate environment (optional, but recommended)
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# 2. Place PDFs
cp ~/Documents/*.pdf data/input/

# 3. Process
uv run python -m src.cli batch data/input

# 4. View results
ls data/output/

# 5. Open in browser
open data/output/my-file/my-file.html  # Mac
xdg-open data/output/my-file/my-file.html  # Linux
start data\output\my-file\my-file.html  # Windows
```

## Tips for Best Results

### 1. High-Quality PDFs

- Use original PDFs, not scans if possible
- Higher resolution = better results

### 2. Complex Documents

- Tables are automatically detected
- Handwritten notes are processed
- Multi-column layouts are preserved

### 3. Performance

- More workers = faster processing
- But watch memory usage
- Typical: 2-4GB per worker

### 4. Output Quality

- Markdown: Great for version control
- HTML: View in browser
- Both preserve structure

## Need Help?

1. Check **README.md** for full documentation
2. Review **QUICKSTART.md** for quick reference
3. See **examples/example_usage.py** for programmatic use
4. Create a GitHub issue for bugs

## Success

You're now ready to convert PDFs with Agentic OCR! 🎉

Try it with your first PDF and see the lossless quality conversion in action.

---

**Questions?** Check the [README.md](README.md) for more details.

**Issues?** Create a GitHub issue with details about your setup and the problem.
