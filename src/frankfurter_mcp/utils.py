"""Utility functions for currency exchange rate processing."""

from datetime import datetime


def convert_to_korean_format(jpy_rate: float) -> float:
    """
    Convert 1 JPY rate to 100 JPY basis (Korean convention).

    Args:
        jpy_rate: Exchange rate for 1 JPY

    Returns:
        Exchange rate for 100 JPY

    Example:
        >>> convert_to_korean_format(9.4062)
        940.62
    """
    return jpy_rate * 100


def format_rate_for_display(
    from_currency: str,
    to_currency: str,
    rate: float
) -> str:
    """
    Format exchange rate for display.

    Args:
        from_currency: Base currency code
        to_currency: Target currency code
        rate: Exchange rate

    Returns:
        Formatted string representation of the exchange rate

    Example:
        >>> format_rate_for_display("JPY", "KRW", 9.4062)
        '1 JPY = 9.4062 KRW'
    """
    if from_currency == "JPY" and to_currency == "KRW":
        kr_rate = convert_to_korean_format(rate)
        return f"100 {from_currency} = {kr_rate:.2f} {to_currency}"
    return f"1 {from_currency} = {rate:.4f} {to_currency}"


def validate_date_format(date_str: str) -> bool:
    """
    Validate date string is in YYYY-MM-DD format.

    Args:
        date_str: Date string to validate

    Returns:
        True if valid, False otherwise

    Example:
        >>> validate_date_format("2025-11-23")
        True
        >>> validate_date_format("2025-13-01")
        False
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_date_range(start_date: str, end_date: str) -> bool:
    """
    Validate that start date is before or equal to end date.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        True if start_date <= end_date, False otherwise

    Example:
        >>> validate_date_range("2025-11-01", "2025-11-30")
        True
        >>> validate_date_range("2025-11-30", "2025-11-01")
        False
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        return start <= end
    except ValueError:
        return False
