"""Model management: download, setup, and run Llamafile server."""

import os
import platform
import subprocess
import time
from pathlib import Path
from typing import Optional

import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.config import settings

console = Console()


def download_model(force: bool = False) -> Path:
    """Download the granite-docling-258M model if not present.

    Args:
        force: Force re-download even if file exists

    Returns:
        Path to the downloaded model file
    """
    model_path = settings.model_path

    if model_path.exists() and not force:
        console.print(f"✓ Model already exists at: {model_path}", style="green")
        return model_path

    console.print(f"Downloading model from: {settings.model_url}", style="yellow")
    model_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Downloading model...", total=None)

            response = requests.get(settings.model_url, stream=True, timeout=300)
            response.raise_for_status()

            total_size = int(response.headers.get("content-length", 0))
            progress.update(task, total=total_size)

            with open(model_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        progress.update(task, advance=len(chunk))

        console.print(f"✓ Model downloaded successfully to: {model_path}", style="green")
        return model_path

    except Exception as e:
        console.print(f"✗ Failed to download model: {e}", style="red")
        raise


def download_llamafile(force: bool = False) -> Path:
    """Download the latest Llamafile executable.

    Args:
        force: Force re-download even if file exists

    Returns:
        Path to the Llamafile executable
    """
    system = platform.system().lower()
    machine = platform.machine().lower()

    # Use specific version that we know works
    version = "0.9.3"
    
    # Determine the correct Llamafile URL based on platform
    if system == "linux":
        if "x86_64" in machine or "amd64" in machine:
            llamafile_url = f"https://github.com/Mozilla-Ocho/llamafile/releases/download/{version}/llamafile-{version}"
        else:
            llamafile_url = f"https://github.com/Mozilla-Ocho/llamafile/releases/download/{version}/llamafile-{version}"
    elif system == "darwin":  # macOS
        llamafile_url = f"https://github.com/Mozilla-Ocho/llamafile/releases/download/{version}/llamafile-{version}"
    elif system == "windows":
        llamafile_url = f"https://github.com/Mozilla-Ocho/llamafile/releases/download/{version}/llamafile-{version}"
    else:
        raise RuntimeError(f"Unsupported platform: {system}")

    llamafile_path = Path("llamafile.exe" if system == "windows" else "llamafile")

    if llamafile_path.exists() and not force:
        console.print(f"✓ Llamafile already exists at: {llamafile_path}", style="green")
        return llamafile_path

    console.print(f"Downloading Llamafile from: {llamafile_url}", style="yellow")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Downloading Llamafile...", total=None)

            # Download with proper headers and redirect handling
            response = requests.get(
                llamafile_url,
                stream=True,
                timeout=300,
                allow_redirects=True,
                headers={
                    "Accept": "application/octet-stream",
                    "User-Agent": "Mozilla/5.0"
                }
            )
            response.raise_for_status()

            total_size = int(response.headers.get("content-length", 0))
            progress.update(task, total=total_size)

            # Download and save to the final path
            downloaded = 0
            with open(llamafile_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        progress.update(task, advance=len(chunk))

        # Make executable on Unix-like systems
        if system != "windows":
            llamafile_path.chmod(0o755)

        # Verify download
        if llamafile_path.exists() and llamafile_path.stat().st_size > 0:
            size_mb = llamafile_path.stat().st_size / (1024 * 1024)
            console.print(
                f"✓ Llamafile downloaded successfully ({size_mb:.1f} MB): {llamafile_path}",
                style="green"
            )
        else:
            raise RuntimeError("Downloaded file is empty or missing")

        return llamafile_path

    except requests.exceptions.HTTPError as e:
        console.print(f"✗ HTTP Error downloading Llamafile: {e}", style="red")
        console.print(f"✗ URL attempted: {llamafile_url}", style="dim")
        console.print("\n💡 Manual download instructions:", style="yellow")
        console.print(f"  1. Visit: https://github.com/Mozilla-Ocho/llamafile/releases/tag/{version}", style="cyan")
        console.print(f"  2. Download: llamafile-{version}", style="cyan")
        console.print(f"  3. Save as: {llamafile_path.absolute()}", style="cyan")
        raise
    except Exception as e:
        console.print(f"✗ Failed to download Llamafile: {e}", style="red")
        raise


class LlamafileServer:
    """Manage Llamafile server lifecycle."""

    def __init__(self) -> None:
        """Initialize the Llamafile server manager."""
        self.process: Optional[subprocess.Popen[bytes]] = None
        self.llamafile_path: Optional[Path] = None
        self.model_path: Optional[Path] = None

    def start(self) -> None:
        """Start the Llamafile server."""
        if self.process is not None:
            console.print("✓ Server already running", style="yellow")
            return

        # Download dependencies if needed
        self.model_path = download_model()
        self.llamafile_path = download_llamafile()

        console.print("Starting Llamafile server...", style="yellow")

        cmd = [
            str(self.llamafile_path),
            "-m",
            str(self.model_path),
            "--port",
            str(settings.llamafile_port),
            "--threads",
            str(settings.llamafile_threads),
            "--ctx-size",
            "4096",
        ]

        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env={**os.environ, "LLAMAFILE_LOG": "1"},
            )

            # Wait for server to be ready
            self._wait_for_server()
            console.print(
                f"✓ Llamafile server started on port {settings.llamafile_port}", style="green"
            )

        except Exception as e:
            console.print(f"✗ Failed to start Llamafile server: {e}", style="red")
            raise

    def _wait_for_server(self, timeout: int = 60) -> None:
        """Wait for the server to be ready.

        Args:
            timeout: Maximum time to wait in seconds
        """
        url = f"http://localhost:{settings.llamafile_port}/health"
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=1)
                if response.status_code == 200:
                    return
            except requests.exceptions.RequestException:
                pass
            time.sleep(1)

        raise TimeoutError("Llamafile server failed to start within timeout period")

    def stop(self) -> None:
        """Stop the Llamafile server."""
        if self.process is None:
            return

        console.print("Stopping Llamafile server...", style="yellow")
        self.process.terminate()

        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()

        self.process = None
        console.print("✓ Llamafile server stopped", style="green")

    def __enter__(self) -> "LlamafileServer":
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, *args: object) -> None:
        """Context manager exit."""
        self.stop()

