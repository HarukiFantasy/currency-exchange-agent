"""Tests for Frankfurter API client."""

import pytest
from frankfurter_mcp.api_client import FrankfurterClient


@pytest.mark.asyncio
async def test_get_currencies():
    """Test fetching supported currencies."""
    async with FrankfurterClient() as client:
        currencies = await client.get_currencies()

        # Check that we got a dictionary
        assert isinstance(currencies, dict)

        # Check for common currencies
        assert "USD" in currencies
        assert "JPY" in currencies
        assert "KRW" in currencies
        assert "EUR" in currencies

        # Check that values are currency names
        assert isinstance(currencies["USD"], str)
        assert len(currencies["USD"]) > 0


@pytest.mark.asyncio
async def test_get_latest_rate():
    """Test fetching latest exchange rate."""
    async with FrankfurterClient() as client:
        data = await client.get_latest_rate("JPY", ["KRW"])

        # Check response structure
        assert "rates" in data
        assert "KRW" in data["rates"]
        assert "base" in data
        assert data["base"] == "JPY"
        assert "date" in data

        # Check rate is a positive number
        rate = data["rates"]["KRW"]
        assert isinstance(rate, (int, float))
        assert rate > 0


@pytest.mark.asyncio
async def test_get_latest_rate_multiple():
    """Test fetching latest rates for multiple currencies."""
    async with FrankfurterClient() as client:
        data = await client.get_latest_rate("USD", ["EUR", "JPY", "KRW"])

        assert "rates" in data
        assert "EUR" in data["rates"]
        assert "JPY" in data["rates"]
        assert "KRW" in data["rates"]
        assert data["base"] == "USD"


@pytest.mark.asyncio
async def test_get_historical_rate():
    """Test fetching historical exchange rate."""
    async with FrankfurterClient() as client:
        data = await client.get_historical_rate("2025-11-15", "JPY", ["KRW"])

        # Check response structure
        assert "rates" in data
        assert "KRW" in data["rates"]
        assert "base" in data
        assert data["base"] == "JPY"
        assert "date" in data

        # Check rate is a positive number
        rate = data["rates"]["KRW"]
        assert isinstance(rate, (int, float))
        assert rate > 0


@pytest.mark.asyncio
async def test_get_time_series():
    """Test fetching time series data."""
    async with FrankfurterClient() as client:
        data = await client.get_time_series(
            "2025-11-14", "2025-11-21", "JPY", ["KRW"]
        )

        # Check response structure
        assert "rates" in data
        assert "base" in data
        assert data["base"] == "JPY"

        # Check that rates is a dict with date keys
        assert isinstance(data["rates"], dict)
        assert len(data["rates"]) > 0

        # Check one of the rate entries
        for date_key, rate_data in data["rates"].items():
            assert "KRW" in rate_data
            assert isinstance(rate_data["KRW"], (int, float))
            assert rate_data["KRW"] > 0
            break  # Just check the first one


@pytest.mark.asyncio
async def test_client_reusability():
    """Test that client can make multiple requests."""
    client = FrankfurterClient()

    try:
        # First request
        data1 = await client.get_latest_rate("USD", ["EUR"])
        assert "rates" in data1

        # Second request with same client
        data2 = await client.get_latest_rate("JPY", ["KRW"])
        assert "rates" in data2
    finally:
        await client.close()
