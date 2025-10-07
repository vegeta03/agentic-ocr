"""PDF processing utilities for extraction and preparation."""

from pathlib import Path
from typing import Optional

from pdf2image import convert_from_path
from PIL import Image
from rich.console import Console

from src.config import settings

console = Console()


def extract_pdf_pages(
    pdf_path: Path,
    output_dir: Optional[Path] = None,
    dpi: Optional[int] = None,
    fmt: str = "png",
) -> list[Path]:
    """Extract pages from PDF as images.

    Args:
        pdf_path: Path to the PDF file
        output_dir: Directory to save extracted images (optional)
        dpi: DPI for image extraction (default from settings)
        fmt: Image format (png, jpg, jpeg)

    Returns:
        List of paths to extracted image files
    """
    if output_dir is None:
        output_dir = settings.temp_dir / pdf_path.stem

    if dpi is None:
        dpi = settings.dpi

    output_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"Extracting pages from {pdf_path.name} at {dpi} DPI...", style="cyan")

    try:
        images = convert_from_path(
            str(pdf_path),
            dpi=dpi,
            fmt=fmt,
            output_folder=str(output_dir),
            paths_only=False,
        )

        image_paths: list[Path] = []
        for i, image in enumerate(images, start=1):
            image_path = output_dir / f"page_{i:04d}.{fmt}"
            image.save(image_path, fmt.upper())
            image_paths.append(image_path)

        console.print(
            f"✓ Extracted {len(image_paths)} pages from {pdf_path.name}", style="green"
        )
        return image_paths

    except Exception as e:
        console.print(f"✗ Failed to extract pages from {pdf_path.name}: {e}", style="red")
        raise


def optimize_image(image_path: Path, max_size: tuple[int, int] = (3000, 3000)) -> Path:
    """Optimize image for processing.

    Args:
        image_path: Path to the image file
        max_size: Maximum width and height

    Returns:
        Path to the optimized image (same as input)
    """
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")

            # Resize if too large
            if img.width > max_size[0] or img.height > max_size[1]:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                img.save(image_path, quality=95)
                console.print(f"✓ Optimized image: {image_path.name}", style="green")

        return image_path

    except Exception as e:
        console.print(f"⚠ Failed to optimize {image_path.name}: {e}", style="yellow")
        return image_path


def get_pdf_metadata(pdf_path: Path) -> dict[str, any]:
    """Extract metadata from PDF file.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Dictionary containing PDF metadata
    """
    try:
        from pypdfium2 import PdfDocument

        pdf = PdfDocument(str(pdf_path))
        metadata = {
            "path": pdf_path,
            "name": pdf_path.name,
            "size_bytes": pdf_path.stat().st_size,
            "pages": len(pdf),
        }
        pdf.close()

        return metadata

    except Exception as e:
        console.print(f"⚠ Failed to extract metadata from {pdf_path.name}: {e}", style="yellow")
        return {
            "path": pdf_path,
            "name": pdf_path.name,
            "size_bytes": pdf_path.stat().st_size,
            "pages": 0,
        }

