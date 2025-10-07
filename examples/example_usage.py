"""
Example usage of the Agentic OCR system programmatically.

This script demonstrates how to use the system's components directly
without the CLI interface.
"""

from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.langgraph_workflow import PDFProcessingWorkflow
from src.batch_processor import create_batch_processor
from src.model_manager import LlamafileServer


def example_single_pdf() -> None:
    """Process a single PDF file."""
    print("=== Example 1: Single PDF Processing ===\n")

    # Configure paths
    pdf_path = Path("data/input/sample.pdf")
    output_dir = Path("data/output/sample")

    if not pdf_path.exists():
        print(f"Please place a PDF file at: {pdf_path}")
        return

    # Create workflow
    workflow = PDFProcessingWorkflow()

    # Process the PDF
    result = workflow.process_pdf(pdf_path, output_dir)

    # Check result
    if result["status"] == "completed":
        print(f"\n✓ Success!")
        print(f"Output files: {result['saved_files']}")
    else:
        print(f"\n✗ Failed: {result['errors']}")


def example_batch_processing() -> None:
    """Process multiple PDF files in batch."""
    print("\n=== Example 2: Batch Processing ===\n")

    # Configure paths
    input_dir = Path("data/input")
    output_dir = Path("data/output")

    # Check for PDFs
    pdf_files = list(input_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in: {input_dir}")
        return

    print(f"Found {len(pdf_files)} PDF file(s)")

    # Create batch processor
    processor = create_batch_processor(max_workers=4)

    # Process all PDFs
    results = processor.process_directory(input_dir, output_dir)

    # Print summary
    successful = sum(1 for r in results if r["status"] == "completed")
    print(f"\n✓ Processed: {successful}/{len(results)} files")


def example_custom_configuration() -> None:
    """Use custom configuration settings."""
    print("\n=== Example 3: Custom Configuration ===\n")

    # Customize settings
    settings.max_workers = 2
    settings.dpi = 300
    settings.output_markdown = True
    settings.output_html = False

    print(f"Configuration:")
    print(f"  Workers: {settings.max_workers}")
    print(f"  DPI: {settings.dpi}")
    print(f"  Output: Markdown only")

    # Use the configured settings
    # ... (same as other examples)


def example_with_llamafile_server() -> None:
    """Process PDFs with Llamafile server running."""
    print("\n=== Example 4: With Llamafile Server ===\n")

    pdf_path = Path("data/input/sample.pdf")
    output_dir = Path("data/output/sample")

    if not pdf_path.exists():
        print(f"Please place a PDF file at: {pdf_path}")
        return

    # Start Llamafile server
    with LlamafileServer() as server:
        print("✓ Llamafile server started")

        # Process PDF
        workflow = PDFProcessingWorkflow()
        result = workflow.process_pdf(pdf_path, output_dir)

        if result["status"] == "completed":
            print(f"\n✓ Success!")
        else:
            print(f"\n✗ Failed: {result['errors']}")

    print("✓ Llamafile server stopped")


def example_error_handling() -> None:
    """Demonstrate error handling."""
    print("\n=== Example 5: Error Handling ===\n")

    # Try to process non-existent file
    pdf_path = Path("data/input/nonexistent.pdf")
    output_dir = Path("data/output/test")

    workflow = PDFProcessingWorkflow()

    try:
        result = workflow.process_pdf(pdf_path, output_dir)

        if result["status"] == "failed":
            print("Expected failure occurred:")
            for error in result["errors"]:
                print(f"  - {error}")
    except Exception as e:
        print(f"Exception caught: {e}")


def main() -> None:
    """Run all examples."""
    print("Agentic OCR - Usage Examples")
    print("=" * 50)

    # Ensure directories exist
    settings.ensure_directories()

    # Run examples
    try:
        example_single_pdf()
    except Exception as e:
        print(f"Example 1 error: {e}")

    try:
        example_batch_processing()
    except Exception as e:
        print(f"Example 2 error: {e}")

    try:
        example_custom_configuration()
    except Exception as e:
        print(f"Example 3 error: {e}")

    # Uncomment to test Llamafile server
    # example_with_llamafile_server()

    try:
        example_error_handling()
    except Exception as e:
        print(f"Example 5 error: {e}")

    print("\n" + "=" * 50)
    print("Examples completed!")
    print("\nNote: Some examples may show errors if no PDF files are present.")
    print("Place PDF files in data/input/ to test successfully.")


if __name__ == "__main__":
    main()

