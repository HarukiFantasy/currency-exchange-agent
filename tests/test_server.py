"""Integration tests for FastMCP server."""

import pytest
from frankfurter_mcp.server import mcp, get_purchasing_examples_krw
from frankfurter_mcp.api_client import FrankfurterClient


def test_server_initialization():
    """Test that MCP server is properly initialized."""
    assert mcp.name == "Frankfurter Exchange Rate Server"
    assert mcp.version == "0.1.0"


@pytest.mark.asyncio
async def test_integration_currencies():
    """Integration test: Fetch supported currencies through API client."""
    async with FrankfurterClient() as client:
        currencies = await client.get_currencies()

        # Verify we got common currencies
        assert isinstance(currencies, dict)
        assert "USD" in currencies
        assert "JPY" in currencies
        assert "KRW" in currencies
        assert "EUR" in currencies


@pytest.mark.asyncio
async def test_integration_latest_rate():
    """Integration test: Fetch latest rate through API client."""
    async with FrankfurterClient() as client:
        data = await client.get_latest_rate("JPY", ["KRW"])

        # Verify response structure
        assert "rates" in data
        assert "KRW" in data["rates"]
        assert data["base"] == "JPY"
        assert data["rates"]["KRW"] > 0


@pytest.mark.asyncio
async def test_integration_historical_rate():
    """Integration test: Fetch historical rate through API client."""
    async with FrankfurterClient() as client:
        data = await client.get_historical_rate("2025-11-15", "JPY", ["KRW"])

        # Verify response structure
        assert "rates" in data
        assert "KRW" in data["rates"]
        assert data["base"] == "JPY"
        assert data["rates"]["KRW"] > 0


@pytest.mark.asyncio
async def test_integration_time_series():
    """Integration test: Fetch time series through API client."""
    async with FrankfurterClient() as client:
        data = await client.get_time_series("2025-11-14", "2025-11-21", "JPY", ["KRW"])

        # Verify response structure
        assert "rates" in data
        assert isinstance(data["rates"], dict)
        assert len(data["rates"]) > 0

        # Check a sample date entry
        for date_key, rate_data in data["rates"].items():
            assert "KRW" in rate_data
            assert rate_data["KRW"] > 0
            break


def test_get_purchasing_examples_krw_helper():
    """Test the get_purchasing_examples_krw helper function."""
    # Test with 50,000 KRW
    result = get_purchasing_examples_krw(50000, count=3)

    # Should return dict with examples and metadata
    assert "examples" in result
    assert "price_data_date" in result
    assert "data_source" in result

    examples = result["examples"]

    # Should return items
    assert len(examples) > 0
    assert len(examples) <= 3

    # Each example should have required fields
    for example in examples:
        assert "item" in example
        assert "quantity" in example
        assert "unit_price" in example
        assert "category" in example
        assert "약" in example["quantity"]
        assert "원" in example["unit_price"]


def test_get_purchasing_examples_krw_small_amount():
    """Test purchasing examples with small amount."""
    # Test with 2,000 KRW (should only match very cheap items)
    result = get_purchasing_examples_krw(2000, count=3)
    examples = result["examples"]

    # Should have at least one item (편의점 삼각김밥, PC방, 버스 등)
    assert len(examples) >= 1


def test_get_purchasing_examples_krw_large_amount():
    """Test purchasing examples with large amount."""
    # Test with 100,000 KRW
    result = get_purchasing_examples_krw(100000, count=3)
    examples = result["examples"]

    # Should return multiple items
    assert len(examples) > 0

    # Check that quantities are reasonable (not more than 100)
    for example in examples:
        quantity_str = example["quantity"].replace("약 ", "").replace("개", "")
        quantity = int(quantity_str)
        assert 1 <= quantity <= 100


@pytest.mark.asyncio
async def test_integration_convert_usd_to_krw():
    """Integration test: Full conversion flow for USD to KRW."""
    async with FrankfurterClient() as client:
        # Test converting 100 USD to KRW
        data = await client.get_latest_rate("USD", ["KRW"])
        krw_amount = 100 * data["rates"]["KRW"]

        # Get purchasing examples
        result = get_purchasing_examples_krw(krw_amount, count=3)
        examples = result["examples"]

        # Verify we got examples
        assert len(examples) > 0
        assert all("item" in ex for ex in examples)
        assert all("quantity" in ex for ex in examples)

        # Verify metadata
        assert result["price_data_date"] == "2025년 1월"
        assert "한국" in result["data_source"]


@pytest.mark.asyncio
async def test_integration_convert_jpy_to_krw():
    """Integration test: JPY to KRW conversion."""
    async with FrankfurterClient() as client:
        # Test converting 10000 JPY to KRW
        data = await client.get_latest_rate("JPY", ["KRW"])
        krw_amount = 10000 * data["rates"]["KRW"]

        # Get purchasing examples
        result = get_purchasing_examples_krw(krw_amount, count=3)
        examples = result["examples"]

        # Verify we got examples
        assert len(examples) > 0


@pytest.mark.asyncio
async def test_integration_krw_to_usd_ai_instruction():
    """Integration test: KRW to USD should provide AI instruction."""
    async with FrankfurterClient() as client:
        # Test converting 100000 KRW to USD
        data = await client.get_latest_rate("KRW", ["USD"])
        usd_amount = 100000 * data["rates"]["USD"]

        # Verify conversion works
        assert usd_amount > 0
        # AI instruction will be provided by the tool, not the helper function
