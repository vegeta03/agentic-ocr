"""High-performance batch processing with multiprocessing."""

import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Callable

from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TaskProgressColumn,
    TimeRemainingColumn,
    TextColumn,
)

from src.config import settings
from src.langgraph_workflow import PDFProcessingWorkflow, ProcessingState

console = Console()


def process_single_pdf(pdf_path: Path, output_dir: Path) -> ProcessingState:
    """Process a single PDF file (worker function).

    Args:
        pdf_path: Path to the PDF file
        output_dir: Directory for output files

    Returns:
        Processing state result
    """
    workflow = PDFProcessingWorkflow()
    return workflow.process_pdf(pdf_path, output_dir)


class BatchProcessor:
    """High-performance batch processor for multiple PDFs."""

    def __init__(
        self,
        max_workers: int | None = None,
        batch_size: int | None = None,
    ) -> None:
        """Initialize the batch processor.

        Args:
            max_workers: Maximum number of parallel workers (default from settings)
            batch_size: Batch size for processing (default from settings)
        """
        self.max_workers = max_workers or settings.max_workers
        self.batch_size = batch_size or settings.batch_size

        # Adjust workers based on CPU count
        cpu_count = mp.cpu_count()
        if self.max_workers > cpu_count:
            console.print(
                f"⚠ Reducing workers from {self.max_workers} to {cpu_count} (CPU count)",
                style="yellow",
            )
            self.max_workers = cpu_count

    def process_directory(
        self,
        input_dir: Path,
        output_dir: Path,
        pattern: str = "*.pdf",
    ) -> list[ProcessingState]:
        """Process all PDF files in a directory.

        Args:
            input_dir: Input directory containing PDF files
            output_dir: Output directory for converted files
            pattern: Glob pattern for PDF files

        Returns:
            List of processing results
        """
        pdf_files = sorted(input_dir.glob(pattern))

        if not pdf_files:
            console.print(f"⚠ No PDF files found in {input_dir}", style="yellow")
            return []

        console.print(
            f"\n[bold cyan]Batch Processing: {len(pdf_files)} PDF(s)[/bold cyan]"
        )
        console.print(f"Workers: {self.max_workers} | Batch Size: {self.batch_size}")

        results: list[ProcessingState] = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(
                "[cyan]Processing PDFs...", total=len(pdf_files)
            )

            with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
                # Submit all tasks
                future_to_pdf = {
                    executor.submit(
                        process_single_pdf,
                        pdf_file,
                        output_dir / pdf_file.stem,
                    ): pdf_file
                    for pdf_file in pdf_files
                }

                # Process results as they complete
                for future in as_completed(future_to_pdf):
                    pdf_file = future_to_pdf[future]
                    try:
                        result = future.result()
                        results.append(result)
                        progress.update(task, advance=1)
                    except Exception as e:
                        console.print(
                            f"✗ Failed to process {pdf_file.name}: {e}", style="red"
                        )
                        progress.update(task, advance=1)

        self._print_summary(results)
        return results

    def process_files(
        self,
        pdf_files: list[Path],
        output_dir: Path,
    ) -> list[ProcessingState]:
        """Process a list of PDF files.

        Args:
            pdf_files: List of PDF file paths
            output_dir: Output directory for converted files

        Returns:
            List of processing results
        """
        if not pdf_files:
            console.print("⚠ No PDF files to process", style="yellow")
            return []

        console.print(
            f"\n[bold cyan]Batch Processing: {len(pdf_files)} PDF(s)[/bold cyan]"
        )
        console.print(f"Workers: {self.max_workers} | Batch Size: {self.batch_size}")

        results: list[ProcessingState] = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            task = progress.add_task(
                "[cyan]Processing PDFs...", total=len(pdf_files)
            )

            with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_pdf = {
                    executor.submit(
                        process_single_pdf,
                        pdf_file,
                        output_dir / pdf_file.stem,
                    ): pdf_file
                    for pdf_file in pdf_files
                }

                for future in as_completed(future_to_pdf):
                    pdf_file = future_to_pdf[future]
                    try:
                        result = future.result()
                        results.append(result)
                        progress.update(task, advance=1)
                    except Exception as e:
                        console.print(
                            f"✗ Failed to process {pdf_file.name}: {e}", style="red"
                        )
                        progress.update(task, advance=1)

        self._print_summary(results)
        return results

    def _print_summary(self, results: list[ProcessingState]) -> None:
        """Print processing summary.

        Args:
            results: List of processing results
        """
        total = len(results)
        successful = sum(1 for r in results if r["status"] == "completed")
        failed = total - successful

        console.print("\n[bold]Processing Summary:[/bold]")
        console.print(f"Total: {total}")
        console.print(f"Successful: {successful}", style="green")
        console.print(f"Failed: {failed}", style="red" if failed > 0 else "green")

        if failed > 0:
            console.print("\n[bold red]Failed Files:[/bold red]")
            for result in results:
                if result["status"] != "completed":
                    pdf_path = Path(result["pdf_path"])
                    errors = result.get("errors", [])
                    console.print(f"✗ {pdf_path.name}: {', '.join(errors)}", style="red")


def create_batch_processor(
    max_workers: int | None = None,
    batch_size: int | None = None,
) -> BatchProcessor:
    """Create a batch processor instance.

    Args:
        max_workers: Maximum number of parallel workers
        batch_size: Batch size for processing

    Returns:
        BatchProcessor instance
    """
    return BatchProcessor(max_workers=max_workers, batch_size=batch_size)

