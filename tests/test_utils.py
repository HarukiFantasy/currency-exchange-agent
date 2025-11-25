"""Tests for utility functions."""

import pytest
from frankfurter_mcp.utils import (
    convert_to_korean_format,
    validate_date_format,
    validate_date_range,
    format_rate_for_display
)


def test_convert_to_korean_format():
    """Test JPY rate conversion to 100 JPY basis."""
    assert convert_to_korean_format(9.4062) == 940.62
    assert convert_to_korean_format(10.0) == 1000.0
    assert convert_to_korean_format(0.5) == 50.0


def test_validate_date_format_valid():
    """Test date format validation with valid dates."""
    assert validate_date_format("2025-11-23") is True
    assert validate_date_format("2025-01-01") is True
    assert validate_date_format("1999-12-31") is True


def test_validate_date_format_invalid():
    """Test date format validation with invalid dates."""
    assert validate_date_format("2025-13-01") is False
    assert validate_date_format("2025-11-32") is False
    assert validate_date_format("invalid") is False
    assert validate_date_format("25-11-2025") is False
    assert validate_date_format("2025/11/23") is False


def test_validate_date_range_valid():
    """Test date range validation with valid ranges."""
    assert validate_date_range("2025-11-01", "2025-11-30") is True
    assert validate_date_range("2025-11-23", "2025-11-23") is True
    assert validate_date_range("2025-01-01", "2025-12-31") is True


def test_validate_date_range_invalid():
    """Test date range validation with invalid ranges."""
    assert validate_date_range("2025-11-30", "2025-11-01") is False
    assert validate_date_range("2026-01-01", "2025-12-31") is False


def test_validate_date_range_invalid_format():
    """Test date range validation with invalid date formats."""
    assert validate_date_range("invalid", "2025-11-30") is False
    assert validate_date_range("2025-11-01", "invalid") is False


def test_format_rate_for_display_jpy_krw():
    """Test formatting for JPY to KRW conversion."""
    result = format_rate_for_display("JPY", "KRW", 9.4062)
    assert result == "100 JPY = 940.62 KRW"


def test_format_rate_for_display_other():
    """Test formatting for other currency pairs."""
    result = format_rate_for_display("USD", "EUR", 0.85)
    assert result == "1 USD = 0.8500 EUR"

    result = format_rate_for_display("GBP", "JPY", 150.25)
    assert result == "1 GBP = 150.2500 JPY"
