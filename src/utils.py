"""Utility functions for Git commit analysis."""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logging(verbose: bool = False) -> logging.Logger:
    """Set up logging configuration.
    
    Args:
        verbose: If True, set log level to DEBUG, otherwise INFO
        
    Returns:
        Configured logger instance
    """
    log_level = logging.DEBUG if verbose else logging.INFO
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(log_level)
    logger.addHandler(console_handler)
    
    return logger


def validate_date_format(date_string: str) -> bool:
    """Validate if a date string is in ISO 8601 format.
    
    Args:
        date_string: Date string to validate
        
    Returns:
        True if valid ISO 8601 format, False otherwise
    """
    try:
        from datetime import datetime
        # Check for space instead of T (invalid format)
        if ' ' in date_string and 'T' not in date_string:
            return False
        datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return True
    except ValueError:
        return False


def resolve_repository_path(path: str) -> Optional[Path]:
    """Resolve and validate repository path.
    
    Args:
        path: Repository path string
        
    Returns:
        Resolved Path object or None if invalid
    """
    try:
        repo_path = Path(path).resolve()
        if repo_path.exists() and repo_path.is_dir():
            return repo_path
        return None
    except Exception:
        return None


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string to specified length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length of the result
        
    Returns:
        Truncated string with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for filesystem
    """
    import re
    # Remove invalid characters for most filesystems
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing whitespace and dots
    sanitized = sanitized.strip(' .')
    # Ensure it's not empty or only underscores
    if not sanitized or sanitized.replace('_', '') == '':
        return "unnamed"
    return sanitized