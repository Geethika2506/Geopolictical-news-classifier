"""
Utility functions for parsing, formatting, and logging.
"""

import json
import logging
import re
import sys


def safe_parse_json(text: str) -> dict:
    """
    Safely parse JSON from text, stripping markdown fences if present.
    
    Handles common LLM output formats:
    - Plain JSON
    - JSON wrapped in ```json ... ``` fences
    - JSON wrapped in ``` ... ``` fences
    
    Args:
        text: Raw text that may contain JSON
        
    Returns:
        Parsed dictionary, or empty dict on failure
    """
    if not text:
        return {}
    
    # Strip whitespace
    text = text.strip()
    
    # Remove markdown code fences
    # Pattern: ```json ... ``` or ``` ... ```
    fence_pattern = r'^```(?:json)?\s*\n?(.*?)\n?```$'
    match = re.match(fence_pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        text = match.group(1).strip()
    
    # Try to parse JSON
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        logging.getLogger(__name__).warning(f"JSON parse error: {e}")
        return {}


def format_list_field(lst: list) -> str:
    """
    Convert Python list to string representation for CSV output.
    
    Args:
        lst: List to format
        
    Returns:
        String representation of the list
    """
    if lst is None:
        return "[]"
    if not isinstance(lst, list):
        return str(lst)
    return str(lst)


def setup_logging(level: int = logging.INFO) -> None:
    """
    Configure basic logging to stdout with timestamps.
    
    Format: YYYY-MM-DD HH:MM:SS,mmm - LEVEL - message
    
    Args:
        level: Logging level (default: INFO)
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
