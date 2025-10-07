"""HuggingFace model management for granite-docling-258M VLM."""

from pathlib import Path
from typing import Optional

from huggingface_hub import snapshot_download
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.config import settings

console = Console()


def download_granite_model(
    model_id: str = "ibm-granite/granite-docling-258M",
    cache_dir: Optional[Path] = None,
    force: bool = False
) -> Path:
    """Download the granite-docling-258M model from HuggingFace.
    
    Args:
        model_id: HuggingFace model ID
        cache_dir: Directory to cache the model (default: models/)
        force: Force re-download even if exists
        
    Returns:
        Path to the downloaded model directory
    """
    if cache_dir is None:
        cache_dir = settings.model_path.parent / "granite-docling-258M"
    
    cache_dir = Path(cache_dir)
    
    # Check if model already exists
    if cache_dir.exists() and not force:
        model_files = list(cache_dir.glob("*.safetensors")) or list(cache_dir.glob("*.bin"))
        if model_files:
            console.print(
                f"✓ Model already exists at: {cache_dir}",
                style="green"
            )
            return cache_dir
    
    console.print(
        f"Downloading granite-docling-258M from HuggingFace ({model_id})...",
        style="yellow"
    )
    console.print(
        "This will download ~500MB of model files",
        style="dim"
    )
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Downloading model...", total=None)
            
            # Download the model using HuggingFace Hub
            model_path = snapshot_download(
                repo_id=model_id,
                cache_dir=str(cache_dir.parent),
                local_dir=str(cache_dir),
                local_dir_use_symlinks=False,
            )
            
            progress.update(task, completed=True)
        
        model_path = Path(model_path)
        console.print(
            f"✓ Model downloaded successfully to: {model_path}",
            style="green"
        )
        
        # Verify model files exist
        model_files = list(model_path.glob("*.safetensors")) or list(model_path.glob("*.bin"))
        if not model_files:
            raise RuntimeError("Model files not found after download")
        
        config_file = model_path / "config.json"
        if not config_file.exists():
            console.print(
                "⚠ config.json not found, model may not load correctly",
                style="yellow"
            )
        
        return model_path
        
    except Exception as e:
        console.print(
            f"✗ Failed to download granite-docling model: {e}",
            style="red"
        )
        console.print(
            "\n💡 Manual download instructions:",
            style="yellow"
        )
        console.print(
            f"  1. Visit: https://huggingface.co/{model_id}",
            style="cyan"
        )
        console.print(
            f"  2. Download model files to: {cache_dir}",
            style="cyan"
        )
        raise


def load_granite_model(model_path: Optional[Path] = None) -> tuple[any, any]:
    """Load the granite-docling-258M model for inference.
    
    Args:
        model_path: Path to the model directory
        
    Returns:
        Tuple of (model, processor) ready for inference
    """
    try:
        from transformers import AutoModel, AutoProcessor
        
        if model_path is None:
            model_path = settings.model_path.parent / "granite-docling-258M"
        
        console.print("Loading granite-docling-258M model...", style="yellow")
        
        # Load the model and processor
        processor = AutoProcessor.from_pretrained(str(model_path))
        model = AutoModel.from_pretrained(
            str(model_path),
            trust_remote_code=True,
            device_map="auto",  # Automatically use available device
        )
        
        console.print(
            "✓ granite-docling-258M model loaded successfully",
            style="green"
        )
        
        return model, processor
        
    except ImportError:
        console.print(
            "✗ transformers library not available. Install with: uv pip install transformers",
            style="red"
        )
        raise
    except Exception as e:
        console.print(
            f"✗ Failed to load granite-docling model: {e}",
            style="red"
        )
        raise


def verify_model(model_path: Optional[Path] = None) -> bool:
    """Verify that the granite-docling model is properly installed.
    
    Args:
        model_path: Path to the model directory
        
    Returns:
        True if model is valid, False otherwise
    """
    if model_path is None:
        model_path = settings.model_path.parent / "granite-docling-258M"
    
    model_path = Path(model_path)
    
    if not model_path.exists():
        console.print(f"✗ Model directory not found: {model_path}", style="red")
        return False
    
    # Check for required files
    required_files = ["config.json"]
    model_files = list(model_path.glob("*.safetensors")) or list(model_path.glob("*.bin"))
    
    if not model_files:
        console.print("✗ No model weight files found", style="red")
        return False
    
    for file in required_files:
        if not (model_path / file).exists():
            console.print(f"✗ Required file missing: {file}", style="red")
            return False
    
    console.print("✓ granite-docling model verification passed", style="green")
    return True

