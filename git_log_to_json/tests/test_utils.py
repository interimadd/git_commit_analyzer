"""Tests for utility functions."""

import logging
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from src.utils import (
    setup_logging,
    validate_date_format,
    resolve_repository_path,
    format_file_size,
    truncate_string,
    sanitize_filename
)


class TestSetupLogging:
    """Test cases for setup_logging function."""

    def test_setup_logging_info_level(self):
        """Test logging setup with INFO level."""
        logger = setup_logging(verbose=False)
        
        assert logger.level == logging.INFO
        assert len(logger.handlers) > 0

    def test_setup_logging_debug_level(self):
        """Test logging setup with DEBUG level."""
        logger = setup_logging(verbose=True)
        
        assert logger.level == logging.DEBUG
        assert len(logger.handlers) > 0

    def teardown_method(self):
        """Clean up logging handlers after each test."""
        # Remove all handlers to avoid interference between tests
        logger = logging.getLogger()
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)


class TestValidateDateFormat:
    """Test cases for validate_date_format function."""

    def test_valid_iso_dates(self):
        """Test valid ISO 8601 date formats."""
        valid_dates = [
            "2024-01-01",
            "2024-01-01T10:00:00",
            "2024-01-01T10:00:00Z",
            "2024-01-01T10:00:00+09:00",
            "2024-12-31T23:59:59",
        ]
        
        for date_str in valid_dates:
            assert validate_date_format(date_str) is True

    def test_invalid_date_formats(self):
        """Test invalid date formats."""
        invalid_dates = [
            "2024/01/01",
            "01-01-2024",
            "2024-13-01",  # Invalid month
            "2024-01-32",  # Invalid day
            "not-a-date",
            "",
            "2024-01-01 10:00:00",  # Space instead of T
        ]
        
        for date_str in invalid_dates:
            assert validate_date_format(date_str) is False


class TestResolveRepositoryPath:
    """Test cases for resolve_repository_path function."""

    def test_valid_directory_path(self):
        """Test with valid directory path."""
        with tempfile.TemporaryDirectory() as temp_dir:
            result = resolve_repository_path(temp_dir)
            assert result is not None
            assert result.exists()
            assert result.is_dir()

    def test_invalid_path(self):
        """Test with invalid path."""
        result = resolve_repository_path("/nonexistent/path")
        assert result is None

    def test_file_instead_of_directory(self):
        """Test with file path instead of directory."""
        with tempfile.NamedTemporaryFile() as temp_file:
            result = resolve_repository_path(temp_file.name)
            assert result is None

    def test_relative_path(self):
        """Test with relative path."""
        result = resolve_repository_path(".")
        assert result is not None
        assert result.is_absolute()


class TestFormatFileSize:
    """Test cases for format_file_size function."""

    def test_zero_bytes(self):
        """Test formatting zero bytes."""
        assert format_file_size(0) == "0 B"

    def test_bytes(self):
        """Test formatting bytes."""
        assert format_file_size(512) == "512.0 B"
        assert format_file_size(1023) == "1023.0 B"

    def test_kilobytes(self):
        """Test formatting kilobytes."""
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(1536) == "1.5 KB"

    def test_megabytes(self):
        """Test formatting megabytes."""
        assert format_file_size(1024 * 1024) == "1.0 MB"
        assert format_file_size(1024 * 1024 * 2.5) == "2.5 MB"

    def test_gigabytes(self):
        """Test formatting gigabytes."""
        assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"

    def test_terabytes(self):
        """Test formatting terabytes."""
        assert format_file_size(1024 * 1024 * 1024 * 1024) == "1.0 TB"

    def test_large_values(self):
        """Test formatting very large values."""
        # Should cap at TB
        very_large = 1024 * 1024 * 1024 * 1024 * 1024
        result = format_file_size(very_large)
        assert "TB" in result


class TestTruncateString:
    """Test cases for truncate_string function."""

    def test_short_string(self):
        """Test string shorter than max length."""
        text = "Short text"
        result = truncate_string(text, 50)
        assert result == "Short text"

    def test_exact_length_string(self):
        """Test string exactly at max length."""
        text = "A" * 50
        result = truncate_string(text, 50)
        assert result == text

    def test_long_string(self):
        """Test string longer than max length."""
        text = "This is a very long string that should be truncated"
        result = truncate_string(text, 20)
        assert len(result) == 20
        assert result.endswith("...")
        assert result == "This is a very lo..."

    def test_custom_max_length(self):
        """Test with custom max length."""
        text = "Hello, World!"
        result = truncate_string(text, 10)
        assert result == "Hello, ..."
        assert len(result) == 10

    def test_very_short_max_length(self):
        """Test with very short max length."""
        text = "Hello"
        result = truncate_string(text, 3)
        assert result == "..."
        assert len(result) == 3


class TestSanitizeFilename:
    """Test cases for sanitize_filename function."""

    def test_valid_filename(self):
        """Test already valid filename."""
        filename = "valid_filename.txt"
        result = sanitize_filename(filename)
        assert result == "valid_filename.txt"

    def test_filename_with_invalid_characters(self):
        """Test filename with invalid characters."""
        filename = "file<name>with:invalid/chars\\and|more?.txt"
        result = sanitize_filename(filename)
        assert result == "file_name_with_invalid_chars_and_more_.txt"

    def test_filename_with_spaces(self):
        """Test filename with leading/trailing spaces."""
        filename = "  filename with spaces  "
        result = sanitize_filename(filename)
        assert result == "filename with spaces"

    def test_filename_with_dots(self):
        """Test filename with leading/trailing dots."""
        filename = "...filename..."
        result = sanitize_filename(filename)
        assert result == "filename"

    def test_empty_filename(self):
        """Test empty filename."""
        filename = ""
        result = sanitize_filename(filename)
        assert result == "unnamed"

    def test_filename_only_invalid_chars(self):
        """Test filename with only invalid characters."""
        filename = "<>:\"/\\|?*"
        result = sanitize_filename(filename)
        assert result == "unnamed"

    def test_filename_only_spaces_and_dots(self):
        """Test filename with only spaces and dots."""
        filename = "  ...  "
        result = sanitize_filename(filename)
        assert result == "unnamed"

    def test_unicode_filename(self):
        """Test filename with unicode characters."""
        filename = "ファイル名.txt"
        result = sanitize_filename(filename)
        assert result == "ファイル名.txt"

    def test_long_filename(self):
        """Test very long filename."""
        filename = "a" * 300 + ".txt"
        result = sanitize_filename(filename)
        # Should not truncate, just sanitize
        assert len(result) == len(filename)
        assert result == filename


class TestUtilsIntegration:
    """Integration tests for utility functions."""

    def test_logging_and_date_validation_together(self):
        """Test using logging and date validation together."""
        logger = setup_logging(verbose=True)
        
        # This should work without issues
        valid_date = "2024-01-01T10:00:00Z"
        assert validate_date_format(valid_date) is True
        
        # Clean up
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

    def test_path_resolution_and_sanitization(self):
        """Test path resolution with sanitized filenames."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a file with a name that needs sanitization
            original_name = "file<with>invalid:chars.txt"
            sanitized_name = sanitize_filename(original_name)
            
            file_path = Path(temp_dir) / sanitized_name
            file_path.write_text("test content")
            
            # Verify the directory can be resolved
            resolved_path = resolve_repository_path(temp_dir)
            assert resolved_path is not None
            
            # Verify the sanitized file exists
            assert (resolved_path / sanitized_name).exists()