#!/usr/bin/env python3
"""Auto-configure Agentic OCR based on system resources."""

import multiprocessing
import os
import psutil
from pathlib import Path


def get_recommended_config() -> dict[str, int]:
    """Determine recommended configuration based on system resources.
    
    Returns:
        Dictionary with recommended MAX_WORKERS and BATCH_SIZE
    """
    # Get system specs
    cpu_count = multiprocessing.cpu_count()
    ram_gb = psutil.virtual_memory().total / (1024 ** 3)
    
    print(f"Detected System Specs:")
    print(f"  CPU Cores: {cpu_count}")
    print(f"  Total RAM: {ram_gb:.1f} GB")
    print()
    
    # Determine configuration
    if cpu_count <= 2 and ram_gb <= 6:
        # Low-spec
        max_workers = 1
        batch_size = 1
        profile = "Low-Spec Laptop"
    elif cpu_count <= 4 and ram_gb <= 10:
        # Standard laptop
        max_workers = 2
        batch_size = 2
        profile = "Standard Laptop"
    elif cpu_count <= 8 and ram_gb <= 20:
        # Desktop PC
        max_workers = min(4, cpu_count - 2)
        batch_size = 3
        profile = "Desktop PC"
    elif cpu_count <= 16 and ram_gb <= 40:
        # High-end workstation
        max_workers = min(8, cpu_count - 4)
        batch_size = 4
        profile = "High-End Workstation"
    else:
        # Cloud / High-spec
        max_workers = min(12, cpu_count - 4)
        batch_size = 6
        profile = "Cloud / High-Spec"
    
    return {
        "MAX_WORKERS": max_workers,
        "BATCH_SIZE": batch_size,
        "MEMORY_LIMIT_GB": int(ram_gb * 0.9),  # Use 90% of RAM
        "CPU_CORES": cpu_count,
        "profile": profile,
    }


def update_env_file(config: dict[str, int]) -> None:
    """Update .env file with recommended configuration.
    
    Args:
        config: Configuration dictionary
    """
    env_path = Path(".env")
    
    if not env_path.exists():
        env_example = Path(".env.example")
        if env_example.exists():
            import shutil
            shutil.copy(env_example, env_path)
            print(f"Created .env from .env.example")
    
    # Read current .env
    if env_path.exists():
        with open(env_path, "r") as f:
            lines = f.readlines()
    else:
        lines = []
    
    # Update configuration values
    keys_to_update = ["MAX_WORKERS", "BATCH_SIZE", "MEMORY_LIMIT_GB", "CPU_CORES"]
    updated_keys = set()
    
    new_lines = []
    for line in lines:
        updated = False
        for key in keys_to_update:
            if line.startswith(f"{key}="):
                new_lines.append(f"{key}={config[key]}\n")
                updated_keys.add(key)
                updated = True
                break
        if not updated:
            new_lines.append(line)
    
    # Add missing keys
    for key in keys_to_update:
        if key not in updated_keys:
            new_lines.append(f"{key}={config[key]}\n")
    
    # Write back
    with open(env_path, "w") as f:
        f.writelines(new_lines)
    
    print(f"Updated .env file with recommended configuration")


def display_config(config: dict[str, int]) -> None:
    """Display recommended configuration.
    
    Args:
        config: Configuration dictionary
    """
    print(f"\nRecommended Configuration ({config['profile']}):")
    print(f"  MAX_WORKERS={config['MAX_WORKERS']}")
    print(f"  BATCH_SIZE={config['BATCH_SIZE']}")
    print(f"  MEMORY_LIMIT_GB={config['MEMORY_LIMIT_GB']}")
    print()
    print("To use this configuration:")
    print(f"  MAX_WORKERS={config['MAX_WORKERS']} BATCH_SIZE={config['BATCH_SIZE']} uv run python -m src.cli batch data/input")
    print()
    print("Or let it use the .env file:")
    print("  uv run python -m src.cli batch data/input")


def main() -> None:
    """Main entry point."""
    print("=" * 60)
    print("Agentic OCR - Auto Configuration")
    print("=" * 60)
    print()
    
    config = get_recommended_config()
    display_config(config)
    
    # Ask to update .env
    response = input("\nUpdate .env file with these settings? (y/n): ").strip().lower()
    if response == 'y':
        update_env_file(config)
        print("\n✓ Configuration updated!")
    else:
        print("\nConfiguration not updated. Use the command above to run with these settings.")
    
    print()


if __name__ == "__main__":
    main()

