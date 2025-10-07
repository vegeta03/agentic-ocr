# Agentic OCR - PDF to Markdown/HTML Converter

A high-performance, production-quality LangGraph-based Agentic AI system for converting PDFs to Markdown/HTML using IBM's Docling library with the `granite-docling-258M` VLM model.

## Features

- 🚀 **High Performance**: Optimized for multi-core processing with batch support
- 🎯 **Lossless Quality**: Preserves complex layouts, tables, and handwritten notes
- 🤖 **Agentic Workflow**: LangGraph-based intelligent processing pipeline
- 🔧 **Flexible**: Support for both single file and batch processing
- 🐳 **Containerized**: Docker and Docker Compose support
- ☁️ **Cloud Ready**: Optimized for GitHub Codespaces (16-core, 64GB RAM)
- 📊 **VLM Pipeline**: IBM Docling with granite-docling-258M model integration from HuggingFace
- 📈 **Quality Metrics**: OCR confidence scores and layout faithfulness indicators for every conversion

## Architecture

```plaintext
PDF Input → Analysis → Preparation → VLM Conversion → Output (MD/HTML)
                ↓           ↓              ↓              ↓
           Metadata    Optimization   Docling+VLM    Save Files
```

## Quick Start

### 1. Setup with uv (Recommended)

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv .venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -e .

# Setup (download models)
uv run python -m src.cli setup
```

### 2. Basic Usage

#### Process a Single PDF

```bash
uv run python -m src.cli process input.pdf
```

#### Process Multiple PDFs (Batch)

```bash
# Place PDFs in data/input directory
uv run python -m src.cli batch data/input

# Or specify custom directories
uv run python -m src.cli batch /path/to/pdfs -o /path/to/output
```

#### Start Llamafile Server (Optional)

```bash
uv run python -m src.cli serve
```

### 3. Docker Usage

#### Build and Run with Docker

```bash
# Build the image
docker build -t agentic-ocr .

# Run single file processing
docker run -v $(pwd)/data:/app/data agentic-ocr \
  python -m src.cli process /app/data/input/file.pdf

# Run batch processing
docker run -v $(pwd)/data:/app/data agentic-ocr \
  python -m src.cli batch /app/data/input
```

#### Docker Compose

```bash
# Start the service
docker-compose up -d

# Process files
docker-compose exec agentic-ocr python -m src.cli batch /app/data/input

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

## Configuration

Configuration is managed through environment variables. Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

### Quick Configuration by Hardware

| Your Machine | Configuration Command |
|-------------|----------------------|
| **Laptop** (4-core, 8GB) | `MAX_WORKERS=2 BATCH_SIZE=2 uv run python -m src.cli batch data/input` |
| **Desktop** (8-core, 16GB) | `MAX_WORKERS=4 BATCH_SIZE=3 uv run python -m src.cli batch data/input` |
| **Workstation** (12-core, 32GB) | `MAX_WORKERS=8 BATCH_SIZE=4 uv run python -m src.cli batch data/input` |
| **Cloud/HPC** (16-core, 64GB) | `MAX_WORKERS=12 BATCH_SIZE=6 uv run python -m src.cli batch data/input` |

**Auto-Configure:** Run `uv run python auto_configure.py` to automatically detect and set optimal values.

### Key Configuration Options

```bash
# Model Configuration
MODEL_PATH=models/ibm-granite-docling-258M-f16.gguf
LLAMAFILE_PORT=8080
LLAMAFILE_THREADS=16

# Processing Configuration (adjust based on your hardware)
MAX_WORKERS=8        # Number of parallel workers
BATCH_SIZE=4         # Batch size for processing

# Quality Settings
DPI=300
IMAGE_FORMAT=png

# Performance
MEMORY_LIMIT_GB=60
CPU_CORES=16
```

### Resource Requirements

**Minimum:**

- CPU: 2 cores
- RAM: 4GB
- Storage: 5GB

**Recommended:**

- CPU: 8 cores
- RAM: 16GB
- Storage: 20GB SSD

**Optimal (GitHub Codespaces):**

- CPU: 16 cores
- RAM: 64GB
- Storage: 64GB SSD

## GitHub Codespaces Setup

This project is optimized for GitHub Codespaces with 16-core, 64GB RAM configuration.

### 1. Create Codespace

1. Click "Code" → "Codespaces" → "New codespace"
2. Select machine type: **16-core, 64GB RAM**
3. Wait for environment setup

### 2. Initialize in Codespace

```bash
# Environment is auto-configured via .devcontainer
# Just run setup
uv run python -m src.cli setup

# Start processing
uv run python -m src.cli batch data/input
```

## CLI Reference

### Commands

#### `setup` - Download and setup models

```bash
uv run python -m src.cli setup [--force]
```

Options:

- `--force`: Force re-download even if files exist

#### `serve` - Start Llamafile server

```bash
uv run python -m src.cli serve
```

#### `process` - Process a single PDF

```bash
uv run python -m src.cli process INPUT [OPTIONS]
```

Options:

- `-o, --output PATH`: Output directory
- `--no-vlm`: Disable VLM pipeline

#### `batch` - Process multiple PDFs

```bash
uv run python -m src.cli batch INPUT_DIR [OPTIONS]
```

Options:

- `-o, --output PATH`: Output directory
- `-w, --workers N`: Number of parallel workers
- `-b, --batch-size N`: Batch size for processing
- `--pattern GLOB`: File pattern (default: *.pdf)
- `--no-vlm`: Disable VLM pipeline

## Performance Optimization

### For GitHub Codespaces (16-core, 64GB RAM)

```bash
# Maximize performance
MAX_WORKERS=12 BATCH_SIZE=6 uv run python -m src.cli batch data/input
```

### Memory Management

- Adjust `MAX_WORKERS` based on available RAM
- Large PDFs: Reduce workers to avoid OOM
- Small PDFs: Increase workers for throughput

### Batch Processing Tips

1. **Optimal Worker Count**: CPU cores - 2 to CPU cores - 4
2. **Batch Size**: 4-8 for balanced memory usage
3. **Monitor**: Use `htop` to watch resource usage

## Project Structure

```bash
agentic-ocr-3/
├── src/
│   ├── __init__.py
│   ├── __main__.py           # Entry point
│   ├── cli.py                # Command-line interface
│   ├── config.py             # Configuration management
│   ├── model_manager.py      # Model download & Llamafile server
│   ├── document_converter.py # IBM Docling integration
│   ├── pdf_processor.py      # PDF extraction utilities
│   ├── langgraph_workflow.py # LangGraph agentic workflow
│   └── batch_processor.py    # High-performance batch processing
├── data/
│   ├── input/               # Input PDFs
│   ├── output/              # Output Markdown/HTML
│   └── temp/                # Temporary files
├── models/                  # Downloaded models
├── .devcontainer/          # GitHub Codespaces config
├── Dockerfile              # Production container
├── docker-compose.yml      # Docker Compose config
├── pyproject.toml          # Project dependencies
└── README.md              # This file
```

## Technical Details

### IBM Docling Integration

The system uses IBM's Docling library with:

- **VLM Pipeline**: Vision Language Model for document understanding
- **granite-docling-258M**: Specialized model for document layout analysis
- **Table Structure**: Advanced table detection and cell matching
- **High Fidelity**: Preserves complex layouts and formatting

### LangGraph Workflow

Agentic workflow stages:

1. **Analysis**: Extract metadata and validate input
2. **Preparation**: Optimize for processing
3. **Conversion**: Apply VLM pipeline with Docling
4. **Output**: Save in Markdown/HTML formats

### Performance Features

- **Multiprocessing**: Parallel PDF processing
- **Batch Processing**: Efficient handling of multiple files
- **Resource Management**: Memory and CPU optimization
- **Progress Tracking**: Rich console output with progress bars

## Troubleshooting

### Model Download Issues

```bash
# Manual download
wget https://huggingface.co/danchev/ibm-granite-docling-258M-GGUF/resolve/main/ibm-granite-docling-258M-f16.gguf -O models/ibm-granite-docling-258M-f16.gguf
```

### Memory Issues

```bash
# Reduce workers and batch size
MAX_WORKERS=4 BATCH_SIZE=2 uv run python -m src.cli batch data/input
```

### Permission Issues (Linux/Mac)

```bash
# Make Llamafile executable
chmod +x llamafile
```

## Development

### Install Development Dependencies

```bash
uv pip install -e '.[dev]'
```

### Code Quality

```bash
# Format code
black src/

# Lint code
ruff check src/

# Type checking
mypy src/
```

### Testing

```bash
pytest tests/
```

## License

MIT License - See LICENSE file for details

## Citation

If you use this system in your research, please cite:

```bibtex
@software{agentic_ocr_2024,
  title = {Agentic OCR: High-Performance PDF to Markdown Converter},
  author = {Your Name},
  year = {2024},
  url = {https://github.com/yourusername/agentic-ocr}
}
```

## Acknowledgments

- **IBM Docling**: Document conversion library
- **LangGraph**: Agentic workflow framework
- **Llamafile**: GGUF model execution
- **granite-docling-258M**: VLM model by IBM

## Support

For issues and questions:

- GitHub Issues: [Create an issue](https://github.com/yourusername/agentic-ocr/issues)
- Documentation: See this README and inline code documentation

## Roadmap

- [ ] GPU acceleration support
- [ ] Additional output formats (DocX, LaTeX)
- [ ] Web UI for interactive processing
- [ ] REST API for integration
- [ ] Batch progress persistence
- [ ] Advanced VLM prompt customization
