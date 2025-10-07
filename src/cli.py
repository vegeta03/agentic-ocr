"""Command-line interface for the agentic OCR system."""

import argparse
import sys
from pathlib import Path

from rich.console import Console

from src.config import settings
from src.batch_processor import create_batch_processor
from src.langgraph_workflow import PDFProcessingWorkflow
# Llamafile server is no longer required for HuggingFace direct usage.
# Kept import for backward compatibility of the 'serve' command; can be removed later.
from src.model_manager import LlamafileServer

console = Console()


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Agentic OCR - Convert PDFs to Markdown/HTML using IBM Docling",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single PDF
  uv run python -m src.cli process input.pdf

  # Process a directory of PDFs
  uv run python -m src.cli batch data/input

  # Process with custom output directory
  uv run python -m src.cli process input.pdf -o output

  # Download required models
  uv run python -m src.cli setup

  # Start Llamafile server
  uv run python -m src.cli serve
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Setup command
    setup_parser = subparsers.add_parser("setup", help="Download and setup required models")
    setup_parser.add_argument(
        "--force", action="store_true", help="Force re-download even if files exist"
    )

    # Serve command (optional legacy; not needed for HuggingFace direct models)
    serve_parser = subparsers.add_parser("serve", help="Start legacy Llamafile server (optional)")

    # Process command
    process_parser = subparsers.add_parser("process", help="Process a single PDF file")
    process_parser.add_argument("input", type=Path, help="Input PDF file")
    process_parser.add_argument(
        "-o", "--output", type=Path, help="Output directory (default: data/output)"
    )
    process_parser.add_argument(
        "--no-vlm", action="store_true", help="Disable VLM pipeline"
    )

    # Batch command
    batch_parser = subparsers.add_parser("batch", help="Process multiple PDF files")
    batch_parser.add_argument(
        "input_dir", type=Path, help="Input directory containing PDF files"
    )
    batch_parser.add_argument(
        "-o", "--output", type=Path, help="Output directory (default: data/output)"
    )
    batch_parser.add_argument(
        "-w", "--workers", type=int, help="Number of parallel workers"
    )
    batch_parser.add_argument(
        "-b", "--batch-size", type=int, help="Batch size for processing"
    )
    batch_parser.add_argument(
        "--pattern", default="*.pdf", help="File pattern to match (default: *.pdf)"
    )
    batch_parser.add_argument(
        "--no-vlm", action="store_true", help="Disable VLM pipeline"
    )

    return parser.parse_args()


def setup_command(force: bool = False) -> int:
    """Execute setup command.

    Args:
        force: Force re-download

    Returns:
        Exit code
    """
    console.print("[bold cyan]Setting up Agentic OCR System[/bold cyan]\n")

    try:
        # Ensure directories exist
        settings.ensure_directories()
        console.print("✓ Created necessary directories", style="green")

        # Skip GGUF/Llamafile download; use HuggingFace model directly

        # Download granite-docling VLM model from HuggingFace (direct)
        try:
            from src.vlm_model_manager import download_granite_model, verify_model
            
            console.print("\nDownloading granite-docling-258M VLM model from HuggingFace...", style="cyan")
            model_path = download_granite_model(force=force)
            
            if verify_model(model_path):
                console.print("✓ granite-docling-258M VLM model ready", style="green")
            else:
                console.print("⚠ Model verification failed, conversion may not work optimally", style="yellow")
        except Exception as e:
            console.print(f"⚠ Failed to download VLM model: {e}", style="yellow")
            console.print("  System will work without VLM support", style="dim")

        console.print("\n[bold green]✓ Setup completed successfully![/bold green]")
        console.print("\n[cyan]Next steps:[/cyan]")
        console.print("  1. Place PDF files in data/input/")
        console.print("  2. Run: uv run python -m src.cli batch data/input")
        return 0

    except Exception as e:
        console.print(f"\n[bold red]✗ Setup failed: {e}[/bold red]")
        return 1


def serve_command() -> int:
    """Execute serve command.

    Returns:
        Exit code
    """
    console.print("[bold cyan]Starting Llamafile Server[/bold cyan]\n")

    try:
        with LlamafileServer() as server:
            console.print(
                f"\n[bold green]Server running on port {settings.llamafile_port}[/bold green]"
            )
            console.print("Press Ctrl+C to stop...")
            try:
                import signal
                signal.pause()
            except KeyboardInterrupt:
                console.print("\n[yellow]Shutting down...[/yellow]")

        return 0

    except Exception as e:
        console.print(f"\n[bold red]✗ Server failed: {e}[/bold red]")
        return 1


def process_command(
    input_file: Path,
    output_dir: Path | None = None,
    use_vlm: bool = True,
) -> int:
    """Execute process command.

    Args:
        input_file: Input PDF file
        output_dir: Output directory
        use_vlm: Whether to use VLM pipeline

    Returns:
        Exit code
    """
    if not input_file.exists():
        console.print(f"[bold red]✗ File not found: {input_file}[/bold red]")
        return 1

    if not input_file.suffix.lower() == ".pdf":
        console.print(f"[bold red]✗ Not a PDF file: {input_file}[/bold red]")
        return 1

    output_dir = output_dir or settings.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        workflow = PDFProcessingWorkflow()
        result = workflow.process_pdf(input_file, output_dir / input_file.stem)

        if result["status"] == "completed":
            console.print("\n[bold green]✓ Processing completed successfully![/bold green]")
            return 0
        else:
            console.print(f"\n[bold red]✗ Processing failed: {result['status']}[/bold red]")
            return 1

    except Exception as e:
        console.print(f"\n[bold red]✗ Processing failed: {e}[/bold red]")
        return 1


def batch_command(
    input_dir: Path,
    output_dir: Path | None = None,
    workers: int | None = None,
    batch_size: int | None = None,
    pattern: str = "*.pdf",
    use_vlm: bool = True,
) -> int:
    """Execute batch command.

    Args:
        input_dir: Input directory
        output_dir: Output directory
        workers: Number of parallel workers
        batch_size: Batch size
        pattern: File pattern
        use_vlm: Whether to use VLM pipeline

    Returns:
        Exit code
    """
    if not input_dir.exists():
        console.print(f"[bold red]✗ Directory not found: {input_dir}[/bold red]")
        return 1

    output_dir = output_dir or settings.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        processor = create_batch_processor(max_workers=workers, batch_size=batch_size)
        results = processor.process_directory(input_dir, output_dir, pattern=pattern)

        successful = sum(1 for r in results if r["status"] == "completed")
        if successful == len(results):
            console.print("\n[bold green]✓ All files processed successfully![/bold green]")
            return 0
        elif successful > 0:
            console.print(
                f"\n[bold yellow]⚠ Partial success: {successful}/{len(results)} files processed[/bold yellow]"
            )
            return 0
        else:
            console.print("\n[bold red]✗ All files failed to process[/bold red]")
            return 1

    except Exception as e:
        console.print(f"\n[bold red]✗ Batch processing failed: {e}[/bold red]")
        return 1


def main() -> int:
    """Main entry point.

    Returns:
        Exit code
    """
    args = parse_args()

    if args.command == "setup":
        return setup_command(force=args.force)

    elif args.command == "serve":
        return serve_command()

    elif args.command == "process":
        return process_command(
            input_file=args.input,
            output_dir=args.output,
            use_vlm=not args.no_vlm,
        )

    elif args.command == "batch":
        return batch_command(
            input_dir=args.input_dir,
            output_dir=args.output,
            workers=args.workers,
            batch_size=args.batch_size,
            pattern=args.pattern,
            use_vlm=not args.no_vlm,
        )

    else:
        console.print("[bold red]No command specified. Use --help for usage.[/bold red]")
        return 1


if __name__ == "__main__":
    sys.exit(main())

