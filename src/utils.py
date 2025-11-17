"""
Utility functions for semantic search project.
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any


def load_markdown_files(directory: str) -> Dict[str, str]:
    """
    Load all markdown files from a directory.
    
    Args:
        directory: Path to directory containing markdown files
        
    Returns:
        Dictionary with filename as key and content as value
    """
    files = {}
    path = Path(directory)
    
    if not path.exists():
        print(f"Warning: Directory {directory} does not exist")
        return files
    
    for md_file in path.glob("*.md"):
        try:
            with open(md_file, "r", encoding="utf-8") as f:
                files[md_file.name] = f.read()
        except Exception as e:
            print(f"Error reading {md_file}: {e}")
    
    return files


def save_json(data: Any, filepath: str) -> None:
    """Save data as JSON file."""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def load_json(filepath: str) -> Any:
    """Load JSON file."""
    if not Path(filepath).exists():
        return None
    with open(filepath, "r") as f:
        return json.load(f)


def ensure_directory(directory: str) -> None:
    """Ensure directory exists."""
    Path(directory).mkdir(parents=True, exist_ok=True)
