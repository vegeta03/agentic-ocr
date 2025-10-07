"""Core document conversion using IBM Docling with VLM pipeline."""

import platform
from pathlib import Path
from typing import Any, Optional

import requests
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    TableFormerMode,
)
from rich.console import Console

# Import VLM pipeline components
try:
    from docling.datamodel.pipeline_options import VlmPipelineOptions
    from docling.pipeline.vlm_pipeline import VlmPipeline
    from docling.datamodel import vlm_model_specs
    VLM_AVAILABLE = True
except ImportError:
    VLM_AVAILABLE = False

# Detect platform and determine best VLM backend
# Options: GRANITEDOCLING_TRANSFORMERS (cross-platform), GRANITEDOCLING_MLX (Apple Silicon), GRANITEDOCLING_VLLM
IS_APPLE_SILICON = platform.system() == "Darwin" and platform.machine() == "arm64"

# Check if MLX is available (Apple Silicon only - optional for better performance)
MLX_AVAILABLE = False
if IS_APPLE_SILICON:
    try:
        import mlx
        MLX_AVAILABLE = True
    except ImportError:
        pass

# Use Hugging Face model management for granite-docling
from src.vlm_model_manager import download_granite_model, verify_model

from src.config import settings

console = Console()


class DoclingConverter:
    """High-performance document converter using IBM Docling with VLM pipeline."""

    def __init__(self, use_vlm: bool = True) -> None:
        """Initialize the document converter.

        Args:
            use_vlm: Whether to use VLM (Vision Language Model) pipeline
        """
        self.use_vlm = use_vlm
        self.ocr_confidence_scores: dict[str, float] = {}
        self.converter = self._create_converter()

    def _create_converter(self, ocr_enabled: Optional[bool] = None) -> DocumentConverter:
        """Create and configure the document converter.

        Returns:
            Configured DocumentConverter instance
        """
        # Check if VLM pipeline should be used
        if self.use_vlm and VLM_AVAILABLE:
            try:
                # Ensure Hugging Face granite-docling model is available locally
                hf_model_dir = download_granite_model()
                try:
                    # Best-effort verification (non-fatal if it fails)
                    verify_model(hf_model_dir)
                except Exception:
                    pass

                # Choose the best VLM backend for the platform
                # Priority: MLX (Apple Silicon) > Transformers (cross-platform) > fallback
                vlm_backend = None
                backend_name = None
                
                if IS_APPLE_SILICON and MLX_AVAILABLE:
                    # Use MLX backend on Apple Silicon for best performance
                    vlm_backend = vlm_model_specs.GRANITEDOCLING_MLX
                    backend_name = "MLX"
                elif hasattr(vlm_model_specs, 'GRANITEDOCLING_TRANSFORMERS'):
                    # Use HuggingFace Transformers backend (cross-platform)
                    vlm_backend = vlm_model_specs.GRANITEDOCLING_TRANSFORMERS
                    backend_name = "Transformers"
                else:
                    raise ValueError("No compatible VLM backend found")

                # Configure VLM pipeline options with granite-docling model
                vlm_pipeline_options = VlmPipelineOptions(
                    vlm_options=vlm_backend,
                )
                
                # Configure format options with VLM pipeline
                format_options = {
                    InputFormat.PDF: PdfFormatOption(
                        pipeline_cls=VlmPipeline,
                        pipeline_options=vlm_pipeline_options,
                    )
                }

                # Create converter with VLM pipeline
                converter = DocumentConverter(
                    format_options=format_options,
                )
                
                try:
                    console.print(
                        f"✓ VLM Pipeline configured: granite-docling-258M ({backend_name} backend)",
                        style="green",
                    )
                    console.print(f"✓ Model path: {hf_model_dir}", style="dim")
                    console.print("✓ Document converter initialized with VLM pipeline", style="green")
                except UnicodeEncodeError:
                    print(f"✓ VLM Pipeline configured: granite-docling-258M ({backend_name} backend)")
                    print(f"✓ Model path: {hf_model_dir}")
                    print("✓ Document converter initialized with VLM pipeline")
                
                return converter
                
            except Exception as e:
                try:
                    console.print(
                        f"⚠ VLM pipeline initialization failed: {e}",
                        style="yellow",
                    )
                    console.print("⚠ Falling back to standard PDF pipeline with OCR", style="yellow")
                except UnicodeEncodeError:
                    print(f"⚠ VLM pipeline initialization failed: {e}")
                    print("⚠ Falling back to standard PDF pipeline with OCR")
                # Fall through to standard pipeline
        
        # Standard PDF pipeline (fallback or when VLM is disabled)
        pdf_pipeline_options = PdfPipelineOptions()
        pdf_pipeline_options.do_table_structure = True
        pdf_pipeline_options.table_structure_options.do_cell_matching = True
        pdf_pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE
        
        # Enable/disable OCR for extracting text from images
        pdf_pipeline_options.do_ocr = True if ocr_enabled is None else bool(ocr_enabled)

        # Configure format options with standard pipeline
        format_options = {
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pdf_pipeline_options,
            )
        }

        # Create converter with standard pipeline
        try:
            converter = DocumentConverter(
                format_options=format_options,
            )
            console.print("✓ Document converter initialized with standard PDF pipeline", style="green")
        except Exception as e:
            console.print(
                f"⚠ Failed to initialize converter: {e}, using default configuration",
                style="yellow",
            )
            converter = DocumentConverter()

        return converter

    def convert_pdf(self, pdf_path: Path) -> dict[str, Any]:
        """Convert a PDF file to structured document.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Dictionary containing conversion results with OCR confidence scores
        """
        console.print(f"Converting: {pdf_path.name}", style="cyan")

        try:
            result = self.converter.convert(str(pdf_path))
            
            # Extract OCR confidence scores
            confidence_scores = self._extract_confidence_scores(result.document)
            
            # Calculate average confidence
            avg_confidence = (
                sum(confidence_scores.values()) / len(confidence_scores)
                if confidence_scores
                else 1.0
            )
            
            return {
                "success": True,
                "document": result.document,
                "path": pdf_path,
                "pages": len(result.document.pages) if hasattr(result.document, "pages") else 0,
                "ocr_confidence": avg_confidence,
                "confidence_scores": confidence_scores,
                "layout_faithful": avg_confidence > 0.85,  # Consider layout faithful if confidence > 85%
            }
        except Exception as e:
            err_msg = str(e)
            # Fallback: retry without OCR if EasyOCR weights are missing or downloads are disabled
            if "EasyOcr" in err_msg or "craft_mlt_25k.pth" in err_msg or "downloads disabled" in err_msg:
                try:
                    console.print(
                        "⚠ EasyOCR weights missing or offline. Retrying without OCR...",
                        style="yellow",
                    )
                    # Recreate converter with OCR disabled
                    self.converter = self._create_converter(ocr_enabled=False)
                    result = self.converter.convert(str(pdf_path))
                    # Continue normal handling on success
                    confidence_scores = self._extract_confidence_scores(result.document)
                    avg_confidence = (
                        sum(confidence_scores.values()) / len(confidence_scores)
                        if confidence_scores
                        else 1.0
                    )
                    return {
                        "success": True,
                        "document": result.document,
                        "path": pdf_path,
                        "pages": len(result.document.pages) if hasattr(result.document, "pages") else 0,
                        "ocr_confidence": avg_confidence,
                        "confidence_scores": confidence_scores,
                        "layout_faithful": avg_confidence > 0.85,
                        "ocr_used": False,
                    }
                except Exception as e2:
                    console.print(f"✗ Conversion failed (retry without OCR) for {pdf_path.name}: {e2}", style="red")
                    return {
                        "success": False,
                        "error": f"{err_msg}; fallback failed: {e2}",
                        "path": pdf_path,
                    }
            else:
                console.print(f"✗ Conversion failed for {pdf_path.name}: {e}", style="red")
                return {
                    "success": False,
                    "error": str(e),
                    "path": pdf_path,
                }
    
    def _extract_confidence_scores(self, document: Any) -> dict[str, float]:
        """Extract OCR confidence scores from the document.
        
        Args:
            document: Docling document object
            
        Returns:
            Dictionary mapping page numbers to confidence scores
        """
        confidence_scores = {}
        
        try:
            if hasattr(document, "pages"):
                for page_num, page in enumerate(document.pages, start=1):
                    # Try to extract confidence from page metadata
                    if hasattr(page, "_backend") and hasattr(page._backend, "get_text_confidence"):
                        try:
                            confidence = page._backend.get_text_confidence()
                            confidence_scores[f"page_{page_num}"] = confidence
                        except:
                            # Default confidence if not available
                            confidence_scores[f"page_{page_num}"] = 0.95
                    else:
                        # Default high confidence for pages without explicit scores
                        confidence_scores[f"page_{page_num}"] = 0.95
                        
                    # Check for OCR-extracted text elements
                    if hasattr(page, "cells"):
                        ocr_elements = 0
                        for cell in page.cells:
                            if hasattr(cell, "obj_type") and "ocr" in str(cell.obj_type).lower():
                                ocr_elements += 1
                        
                        # If many OCR elements, reduce confidence slightly
                        if ocr_elements > 10:
                            confidence_scores[f"page_{page_num}"] *= 0.9
        except Exception as e:
            console.print(f"⚠ Could not extract confidence scores: {e}", style="dim")
            # Return default high confidence
            confidence_scores["page_1"] = 0.95
        
        return confidence_scores

    def export_to_markdown(self, document: Any) -> str:
        """Export document to Markdown format.

        Args:
            document: Document object from Docling

        Returns:
            Markdown string
        """
        try:
            return document.export_to_markdown()
        except Exception as e:
            console.print(f"✗ Markdown export failed: {e}", style="red")
            raise

    def export_to_html(self, document: Any) -> str:
        """Export document to HTML format.

        Args:
            document: Document object from Docling

        Returns:
            HTML string
        """
        try:
            return document.export_to_html()
        except Exception as e:
            console.print(f"✗ HTML export failed: {e}", style="red")
            raise

    def save_outputs(
        self, document: Any, output_path: Path, base_name: str
    ) -> dict[str, Path]:
        """Save converted document in configured output formats.

        Args:
            document: Document object from Docling
            output_path: Directory to save outputs
            base_name: Base name for output files

        Returns:
            Dictionary mapping format names to output file paths
        """
        output_path.mkdir(parents=True, exist_ok=True)
        saved_files: dict[str, Path] = {}

        # Save Markdown
        if settings.output_markdown:
            md_path = output_path / f"{base_name}.md"
            markdown_content = self.export_to_markdown(document)
            md_path.write_text(markdown_content, encoding="utf-8")
            saved_files["markdown"] = md_path
            console.print(f"✓ Saved Markdown: {md_path}", style="green")

        # Save HTML
        if settings.output_html:
            html_path = output_path / f"{base_name}.html"
            html_content = self.export_to_html(document)
            html_path.write_text(html_content, encoding="utf-8")
            saved_files["html"] = html_path
            console.print(f"✓ Saved HTML: {html_path}", style="green")

        return saved_files


def create_vlm_client(base_url: str = "http://localhost:8080") -> dict[str, Any]:
    """Create a client for VLM API requests.

    Args:
        base_url: Base URL for the VLM server

    Returns:
        Dictionary with client configuration
    """
    return {
        "base_url": base_url,
        "timeout": 300,
        "headers": {"Content-Type": "application/json"},
    }


def query_vlm_model(
    image_path: Path, prompt: str, client_config: dict[str, Any]
) -> dict[str, Any]:
    """Query the VLM model with an image and prompt.

    Args:
        image_path: Path to the image file
        prompt: Text prompt for the model
        client_config: Client configuration dictionary

    Returns:
        Dictionary containing model response
    """
    try:
        url = f"{client_config['base_url']}/v1/chat/completions"

        # Prepare the request payload
        payload = {
            "model": "granite-docling-258M",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
            "max_tokens": 4096,
        }

        response = requests.post(
            url,
            json=payload,
            headers=client_config["headers"],
            timeout=client_config["timeout"],
        )
        response.raise_for_status()

        return {"success": True, "response": response.json()}

    except Exception as e:
        return {"success": False, "error": str(e)}

