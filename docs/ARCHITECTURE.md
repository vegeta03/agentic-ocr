# Agentic OCR - System Architecture

## Overview

This document describes the architecture of the Agentic OCR system, a high-performance PDF to Markdown/HTML converter using IBM Docling and LangGraph.

## System Architecture

```plaintext
┌─────────────────────────────────────────────────────────────────┐
│                         CLI Interface                           │
│                         (src/cli.py)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Batch Processor                              │
│                 (src/batch_processor.py)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ ProcessPoolExecutor (Multiprocessing)                     │  │
│  │ - Worker Pool Management                                  │  │
│  │ - Task Distribution                                       │  │
│  │ - Result Collection                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  LangGraph Workflow                              │
│               (src/langgraph_workflow.py)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  State Graph                              │  │
│  │                                                           │  │
│  │  1. Analyze PDF    →    2. Prepare Processing            │  │
│  │         │                        │                        │  │
│  │         ▼                        ▼                        │  │
│  │  3. Convert Document →  4. Save Outputs                  │  │
│  │         │                        │                        │  │
│  │         └────────► Error Handler ◄────────┘              │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
           ┌─────────────────┴─────────────────┐
           │                                   │
           ▼                                   ▼
┌──────────────────────┐          ┌──────────────────────┐
│  Document Converter   │          │   PDF Processor      │
│ (document_converter)  │          │  (pdf_processor)     │
│                       │          │                      │
│ - IBM Docling         │          │ - Page Extraction    │
│ - VLM Pipeline        │          │ - Image Optimization │
│ - Export MD/HTML      │          │ - Metadata Extraction│
└───────────┬───────────┘          └───────────┬──────────┘
            │                                  │
            └────────────┬─────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Model Manager                                 │
│                 (src/model_manager.py)                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Llamafile Server                                          │  │
│  │ - Model Download                                          │  │
│  │ - Server Lifecycle                                        │  │
│  │ - API Interface                                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  granite-docling-258M Model                      │
│                     (GGUF via Llamafile)                        │
│  - Vision Language Model                                         │
│  - Document Layout Understanding                                 │
│  - Table Structure Recognition                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. CLI Interface (`src/cli.py`)

**Purpose**: User-facing command-line interface

**Responsibilities**:

- Parse command-line arguments
- Route commands to appropriate handlers
- Display results and status

**Commands**:

- `setup`: Download models and initialize system
- `serve`: Start Llamafile server
- `process`: Process single PDF file
- `batch`: Process multiple PDF files

### 2. Batch Processor (`src/batch_processor.py`)

**Purpose**: High-performance parallel processing

**Key Features**:

- **Multiprocessing**: Uses `ProcessPoolExecutor` for true parallelism
- **Worker Pool**: Configurable number of workers (default: 8)
- **Progress Tracking**: Rich progress bars and status updates
- **Error Handling**: Graceful handling of failed conversions

**Performance Optimization**:

- CPU-bound: Uses multiple processes (not threads)
- Batch size: Configurable for memory management
- Resource limits: Respects system constraints

### 3. LangGraph Workflow (`src/langgraph_workflow.py`)

**Purpose**: Agentic workflow orchestration

**Architecture**: State machine with conditional edges

**Nodes**:

1. **Analyze PDF**: Extract metadata, validate input
2. **Prepare Processing**: Optimize for conversion
3. **Convert Document**: Apply Docling VLM pipeline
4. **Save Outputs**: Export to Markdown/HTML
5. **Handle Error**: Error recovery and logging

**State Management**:

- Typed state dictionary (`ProcessingState`)
- Immutable state transitions
- Error accumulation

**Decision Points**:

- Continue or error after each stage
- Conditional routing based on state

### 4. Document Converter (`src/document_converter.py`)

**Purpose**: Core conversion logic using IBM Docling

**Key Components**:

#### DoclingConverter Class

- Initializes Docling with VLM pipeline
- Configures PDF processing options
- Manages conversion and export

**Features**:

- **VLM Pipeline**: Uses granite-docling-258M for layout understanding
- **Table Recognition**: Advanced table structure detection
- **Cell Matching**: Accurate table cell boundaries
- **Multiple Formats**: Export to Markdown and HTML

**Configuration**:

```python
pdf_pipeline_options = PdfPipelineOptions()
pdf_pipeline_options.do_table_structure = True
pdf_pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE
```

### 5. PDF Processor (`src/pdf_processor.py`)

**Purpose**: PDF manipulation and preparation

**Functions**:

- `extract_pdf_pages()`: Convert PDF pages to images
- `optimize_image()`: Resize and optimize for processing
- `get_pdf_metadata()`: Extract document metadata

**Features**:

- Configurable DPI (default: 300)
- Image format support (PNG, JPEG)
- Memory-efficient processing

### 6. Model Manager (`src/model_manager.py`)

**Purpose**: Model lifecycle and Llamafile server management

**Key Components**:

#### Model Download

- Downloads granite-docling-258M (GGUF format, 316MB)
- Progress tracking
- Checksum verification

#### Llamafile Server

- Context manager for server lifecycle
- Health check monitoring
- Automatic startup/shutdown

**API**:

```python
with LlamafileServer() as server:
    # Server is running
    process_documents()
# Server automatically stopped
```

### 7. Configuration (`src/config.py`)

**Purpose**: Centralized configuration management

**Implementation**: Pydantic Settings

- Type-safe configuration
- Environment variable support
- Validation
- Default values

**Categories**:

- Model Configuration
- Processing Options
- I/O Paths
- Quality Settings
- Performance Tuning

## Data Flow

### Single PDF Processing

```plaintext
1. User Input
   └─> CLI: process command

2. Workflow Initialization
   └─> Create PDFProcessingWorkflow instance
   └─> Initialize state

3. State Machine Execution
   └─> Analyze PDF
       ├─> Extract metadata
       ├─> Count pages
       └─> Validate input
   
   └─> Prepare Processing
       ├─> Optional page extraction
       └─> Image optimization
   
   └─> Convert Document
       ├─> Load PDF with Docling
       ├─> Apply VLM pipeline
       ├─> Structure recognition
       └─> Document object creation
   
   └─> Save Outputs
       ├─> Export to Markdown
       ├─> Export to HTML
       └─> Write to files

4. Result
   └─> Final state with status
   └─> Output files in directory
```

### Batch Processing

```plaintext
1. User Input
   └─> CLI: batch command
   └─> Input directory path

2. File Discovery
   └─> Glob pattern matching
   └─> Sort files
   └─> Create task list

3. Parallel Execution
   └─> ProcessPoolExecutor
   └─> Submit all tasks
   └─> Each worker:
       ├─> Creates own workflow instance
       ├─> Processes assigned PDF
       └─> Returns result

4. Result Collection
   └─> Aggregate results
   └─> Generate summary
   └─> Display statistics
```

## Performance Characteristics

### CPU Utilization

- **Multiprocessing**: True parallelism across cores
- **Worker Count**: Typically CPU cores - 2 to cores - 4
- **Thread Pool**: Per-worker for I/O operations

### Memory Management

- **Per-Process**: ~2-4GB for typical PDFs
- **Total**: Workers × Per-Process + Base overhead
- **Optimization**: Batch size limits concurrent memory usage

### Disk I/O

- **Sequential Reads**: PDF input
- **Random Writes**: Output files
- **Temporary Storage**: Intermediate images (optional)

### Network I/O

- **Model Download**: One-time setup (316MB)
- **Llamafile API**: Local HTTP (minimal overhead)

## Scalability

### Horizontal Scaling

**Single Machine**:

- Scale workers up to CPU cores
- Memory-bound at ~60GB for 16 workers

**Multi-Machine** (Future):

- Distributed task queue (Celery, RQ)
- Shared storage (S3, NFS)
- Central model server

### Vertical Scaling

**CPU**:

- Linear scaling with core count
- Optimal: 8-16 cores

**Memory**:

- Sub-linear with worker count
- Recommended: 4GB per worker

**Storage**:

- Input: Read-only, cacheable
- Output: Write-heavy, benefits from SSD

## Error Handling

### Levels

1. **File-Level**: Individual PDF failures don't stop batch
2. **Worker-Level**: Process crashes handled by executor
3. **System-Level**: Graceful shutdown on critical errors

### Recovery

- **Retry**: Not implemented (idempotent operations)
- **Logging**: Rich console + file logs
- **State Preservation**: Future feature for resume

## Security Considerations

### Input Validation

- File type checking (.pdf extension)
- Size limits (configurable)
- Path sanitization

### Execution

- Sandboxed: Docker containers
- Resource limits: CPU, memory constraints
- Network isolation: Optional for model server

### Output

- Path traversal prevention
- Overwrite protection (optional)
- Permission management

## Future Enhancements

1. **GPU Acceleration**: CUDA/ROCm support
2. **Advanced VLM**: Custom prompts, fine-tuning
3. **Streaming**: Real-time processing of large PDFs
4. **Caching**: Intermediate results, model outputs
5. **Monitoring**: Prometheus metrics, Grafana dashboards
6. **API**: REST/GraphQL interface
7. **Web UI**: Browser-based interface
8. **Distributed**: Multi-node processing

## References

- [IBM Docling Documentation](https://github.com/DS4SD/docling)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Llamafile Documentation](https://github.com/Mozilla-Ocho/llamafile)
- [granite-docling-258M Model](https://huggingface.co/danchev/ibm-granite-docling-258M-GGUF)
