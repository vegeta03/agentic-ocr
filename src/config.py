"""Configuration management using Pydantic settings."""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Model Configuration
    model_path: Path = Field(
        default=Path("models/ibm-granite-docling-258M-f16.gguf"),
        description="Path to the GGUF model file",
    )
    model_url: str = Field(
        default="https://huggingface.co/danchev/ibm-granite-docling-258M-GGUF/resolve/main/ibm-granite-docling-258M-f16.gguf",
        description="URL to download the model",
    )
    llamafile_port: int = Field(
        default=8080,
        description="Port for Llamafile server",
    )
    llamafile_threads: int = Field(
        default=16,
        description="Number of threads for Llamafile",
    )

    # Processing Configuration
    max_workers: int = Field(
        default=8,
        description="Maximum number of parallel workers",
    )
    batch_size: int = Field(
        default=4,
        description="Batch size for processing",
    )
    enable_gpu: bool = Field(
        default=False,
        description="Enable GPU acceleration if available",
    )

    # Input/Output
    input_dir: Path = Field(
        default=Path("data/input"),
        description="Input directory for PDF files",
    )
    output_dir: Path = Field(
        default=Path("data/output"),
        description="Output directory for converted files",
    )
    temp_dir: Path = Field(
        default=Path("data/temp"),
        description="Temporary directory for intermediate files",
    )

    # Output Formats
    output_markdown: bool = Field(
        default=True,
        description="Generate Markdown output",
    )
    output_html: bool = Field(
        default=True,
        description="Generate HTML output",
    )

    # Quality Settings
    dpi: int = Field(
        default=300,
        description="DPI for PDF to image conversion",
    )
    image_format: Literal["png", "jpg", "jpeg"] = Field(
        default="png",
        description="Image format for intermediate files",
    )

    # Performance
    memory_limit_gb: int = Field(
        default=60,
        description="Memory limit in GB",
    )
    cpu_cores: int = Field(
        default=16,
        description="Number of CPU cores available",
    )

    def ensure_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()

