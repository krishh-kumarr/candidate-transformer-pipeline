"""
Helper utilities for file loading and saving.
"""
import json
import os
from typing import Dict, Any


def load_json_config(file_path: str) -> Dict[str, Any]:
    """Safely loads a JSON configuration file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Configuration file not found at: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_output_json(data: Dict[str, Any], output_path: str) -> None:
    """Saves dictionary data to a JSON file, creating parent directories if needed."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
