"""FastMCP server for Frankfurter currency exchange API."""

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from typing import Annotated
from pydantic import Field

from .api_client import FrankfurterClient
from .utils import (
    convert_to_korean_format,
    validate_date_format,
    validate_date_range
)


# Initialize FastMCP server
mcp = FastMCP(
    name="Frankfurter Exchange Rate Server",
    version="0.1.0"
)

# Initialize API client
client = FrankfurterClient()


# 가격 데이터 기준 정보
PRICE_DATA_DATE = "2025년 1월"

# 한국에서 흔히 구매하는 물품들의 가격 (2025년 1월 기준)
# 출처: 각 업체 공식 홈페이지 및 서울시 공시 요금
KOREAN_ITEMS = [
    {"item": "스타벅스 아메리카노 (Tall)", "price": 4700, "category": "커피/음료"},
    {"item": "CGV 영화표 (평일)", "price": 14000, "category": "영화"},
    {"item": "김밥 (프리미엄)", "price": 4750, "category": "식사"},
    {"item": "편의점 도시락", "price": 5350, "category": "식사"},
    {"item": "김치찌개 백반", "price": 9500, "category": "식사"},
    {"item": "맥도날드 빅맥 세트", "price": 7400, "category": "패스트푸드"},
    {"item": "치킨 (배달 제외)", "price": 23000, "category": "패스트푸드"},
    {"item": "편의점 삼각김밥", "price": 1350, "category": "간식"},
    {"item": "지하철 기본요금", "price": 1550, "category": "교통"},
    {"item": "시내버스 기본요금", "price": 1500, "category": "교통"},
    {"item": "택시 기본요금", "price": 4800, "category": "교통"},
    {"item": "PC방 1시간", "price": 1400, "category": "여가"},
    {"item": "코인노래방 1시간", "price": 5500, "category": "여가"},
]


def get_purchasing_examples_krw(krw_amount: float, count: int = 3) -> dict:
    """
    주어진 원화 금액으로 살 수 있는 물품 예시를 반환 (한국 물가 기준)

    Args:
        krw_amount: 원화 금액
        count: 반환할 물품 개수 (기본값: 3)

    Returns:
        구매 예시 정보를 담은 딕셔너리 (examples, price_data_date)
    """
    examples = []

    # 금액대에 맞는 물품을 선택 (너무 많이 살 수 있거나 적게 살 수 있는 것 제외)
    suitable_items = []
    for item_data in KOREAN_ITEMS:
        quantity = krw_amount / item_data["price"]
        # 최소 1개 이상, 최대 100개 이하 살 수 있는 물품만 선택
        if 1 <= quantity <= 100:
            suitable_items.append({
                "item": item_data["item"],
                "quantity": f"약 {int(quantity)}개",
                "unit_price": f"{item_data['price']:,}원",
                "category": item_data["category"]
            })

    # 가격대별로 정렬
    suitable_items.sort(key=lambda x: int(x["unit_price"].replace("원", "").replace(",", "")))

    if len(suitable_items) <= count:
        examples = suitable_items
    else:
        # 가격대별로 고르게 선택 (저가, 중가, 고가)
        step = len(suitable_items) // count
        for i in range(count):
            index = min(i * step, len(suitable_items) - 1)
            examples.append(suitable_items[index])

    return {
        "examples": examples,
        "price_data_date": PRICE_DATA_DATE,
        "data_source": "한국 (서버 내장 데이터)"
    }


@mcp.tool
async def get_supported_currencies() -> dict:
    """
    Get list of all supported currencies from Frankfurter API.

    Returns a dictionary with currency codes as keys and full names as values.
    Example: {"USD": "United States Dollar", "EUR": "Euro", "JPY": "Japanese Yen", ...}
    """
    try:
        currencies = await client.get_currencies()
        return {
            "success": True,
            "currencies": currencies,
            "count": len(currencies)
        }
    except Exception as e:
        raise ToolError(f"Failed to fetch currencies: {str(e)}")


@mcp.tool
async def get_latest_exchange_rate(
    from_currency: Annotated[str, Field(description="Base currency code (e.g., 'USD', 'JPY', 'KRW')")],
    to_currency: Annotated[str, Field(description="Target currency code (e.g., 'KRW', 'EUR', 'USD')")],
    amount: Annotated[float, Field(
        default=1.0,
        description="Amount to convert (default: 1.0). Used for purchasing power examples."
    )] = 1.0,
    show_korean_format: Annotated[bool, Field(
        default=False,
        description="For JPY->KRW, show as '100 JPY = XXX KRW' instead of '1 JPY = XXX KRW'"
    )] = False
) -> dict:
    """
    Get the latest exchange rate between two currencies with purchasing power examples.

    This tool provides:
    1. Real-time exchange rate from Frankfurter API
    2. Purchasing power examples to help understand the converted amount's value

    Purchasing power examples are provided differently based on conversion type:
    - **Foreign currency -> KRW**: Server provides exact Korean item prices (built-in data)
    - **KRW -> Foreign currency**: AI should provide examples using its knowledge
    - **Foreign currency -> Foreign currency**: AI should provide examples using its knowledge

    For AI-provided examples (KRW->Foreign or Foreign->Foreign), the AI should mention
    specific items with approximate prices. Example format:
    "With $72, you can buy: Big Mac ($5.69) x12, Starbucks Latte ($5.50) x13, or Movie ticket ($15) x4"

    Special feature: For JPY to KRW conversion, use show_korean_format=True
    to display the rate per 100 JPY (Korean convention).

    Args:
        from_currency: Base currency code (e.g., 'USD', 'JPY', 'KRW')
        to_currency: Target currency code (e.g., 'KRW', 'EUR', 'USD')
        amount: Amount to convert (default: 1.0)
        show_korean_format: If True, display JPY->KRW as per 100 JPY (default: False)

    Returns:
        Dictionary containing:
        - Exchange rate information
        - Converted amount
        - Purchasing power examples (for KRW target) or AI instruction (for other targets)
        - Price data date information
    """
    try:
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        data = await client.get_latest_rate(from_currency, [to_currency])
        rate = data["rates"][to_currency]

        # Calculate converted amount
        converted_amount = amount * rate

        # Korean format conversion for display
        display_rate = rate
        if show_korean_format and from_currency == "JPY" and to_currency == "KRW":
            display_rate = convert_to_korean_format(rate)
            display_text = f"100 {from_currency} = {display_rate:.2f} {to_currency}"
        else:
            display_text = f"1 {from_currency} = {display_rate:.4f} {to_currency}"

        result = {
            "success": True,
            "from": from_currency,
            "to": to_currency,
            "rate": rate,
            "display_rate": display_rate,
            "display_text": display_text,
            "date": data["date"],
            "conversion": {
                "original_amount": amount,
                "original_currency": from_currency,
                "converted_amount": round(converted_amount, 2),
                "converted_currency": to_currency
            }
        }

        # 구매력 예시 제공 방식 결정
        if to_currency == "KRW":
            # 외화 -> KRW: 서버가 한국 물가 데이터로 직접 제공
            krw_data = get_purchasing_examples_krw(converted_amount, count=3)
            result["conversion"]["converted_formatted"] = f"{converted_amount:,.0f}원"
            result["purchasing_power"] = {
                "type": "server_provided",
                "examples": krw_data["examples"],
                "price_data_date": krw_data["price_data_date"],
                "data_source": krw_data["data_source"],
                "message": f"{amount:,.0f} {from_currency} = {converted_amount:,.0f}원으로 다음과 같은 물건을 살 수 있습니다:"
            }
        else:
            # KRW -> 외화 또는 외화 -> 외화: AI가 지식 기반으로 제공하도록 안내
            result["purchasing_power"] = {
                "type": "ai_provided",
                "instruction": (
                    f"AI should provide purchasing power examples for {converted_amount:.2f} {to_currency}. "
                    f"Include 3 specific items with approximate prices. "
                    f"Example format: 'With {converted_amount:.2f} {to_currency}, you can buy: "
                    f"[Item1] ([price]) x[quantity], [Item2] ([price]) x[quantity], [Item3] ([price]) x[quantity]'. "
                    f"Mention that prices are based on AI knowledge (January 2025 baseline)."
                ),
                "target_currency": to_currency,
                "target_amount": round(converted_amount, 2),
                "ai_knowledge_date": "2025년 1월",
                "message": f"{amount:,.0f} {from_currency} = {converted_amount:,.2f} {to_currency}"
            }

        return result
    except KeyError as e:
        raise ToolError(f"Currency not found: {str(e)}")
    except Exception as e:
        raise ToolError(f"Failed to fetch exchange rate: {str(e)}")


@mcp.tool
async def get_historical_exchange_rate(
    date: Annotated[str, Field(description="Date in YYYY-MM-DD format (e.g., '2025-11-15')")],
    from_currency: Annotated[str, Field(description="Base currency code")],
    to_currency: Annotated[str, Field(description="Target currency code")],
    show_korean_format: Annotated[bool, Field(default=False)] = False
) -> dict:
    """
    Get exchange rate for a specific date.

    Note:
    - Weekend/holiday dates will return the most recent business day rate
    - Only data from 1999 onwards is available

    Args:
        date: Date in YYYY-MM-DD format (e.g., '2025-11-15')
        from_currency: Base currency code
        to_currency: Target currency code
        show_korean_format: If True, display JPY->KRW as per 100 JPY (default: False)

    Returns:
        Dictionary containing exchange rate information for the specified date
    """
    try:
        # Validate date format
        if not validate_date_format(date):
            raise ToolError("Invalid date format. Use YYYY-MM-DD (e.g., '2025-11-15')")

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        data = await client.get_historical_rate(date, from_currency, [to_currency])
        rate = data["rates"][to_currency]

        # Korean format conversion
        display_rate = rate
        if show_korean_format and from_currency == "JPY" and to_currency == "KRW":
            display_rate = convert_to_korean_format(rate)
            display_text = f"100 {from_currency} = {display_rate:.2f} {to_currency}"
        else:
            display_text = f"1 {from_currency} = {display_rate:.4f} {to_currency}"

        return {
            "success": True,
            "from": from_currency,
            "to": to_currency,
            "rate": rate,
            "display_rate": display_rate,
            "display_text": display_text,
            "date": data["date"],
            "requested_date": date
        }
    except Exception as e:
        raise ToolError(f"Failed to fetch historical rate: {str(e)}")


@mcp.tool
async def get_exchange_rate_trend(
    start_date: Annotated[str, Field(description="Start date in YYYY-MM-DD format")],
    end_date: Annotated[str, Field(description="End date in YYYY-MM-DD format")],
    from_currency: Annotated[str, Field(description="Base currency code")],
    to_currency: Annotated[str, Field(description="Target currency code")],
    show_korean_format: Annotated[bool, Field(default=False)] = False
) -> dict:
    """
    Get exchange rate trends over a date range.

    Returns daily rates for business days only (weekends/holidays excluded).
    Useful for analyzing exchange rate fluctuations over time.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        from_currency: Base currency code
        to_currency: Target currency code
        show_korean_format: If True, display JPY->KRW as per 100 JPY (default: False)

    Returns:
        Dictionary containing trend data with daily rates and statistics (average, min, max)
    """
    try:
        # Validate dates
        if not validate_date_format(start_date) or not validate_date_format(end_date):
            raise ToolError("Invalid date format. Use YYYY-MM-DD")

        if not validate_date_range(start_date, end_date):
            raise ToolError("Start date must be before or equal to end date")

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        data = await client.get_time_series(
            start_date, end_date, from_currency, [to_currency]
        )

        # Convert rate data
        rates_by_date = {}
        for date_key, rate_info in data["rates"].items():
            rate = rate_info[to_currency]
            display_rate = rate

            if show_korean_format and from_currency == "JPY" and to_currency == "KRW":
                display_rate = convert_to_korean_format(rate)

            rates_by_date[date_key] = {
                "rate": rate,
                "display_rate": display_rate
            }

        # Calculate statistics
        all_rates = [r["rate"] for r in rates_by_date.values()]
        avg_rate = sum(all_rates) / len(all_rates) if all_rates else 0
        min_rate = min(all_rates) if all_rates else 0
        max_rate = max(all_rates) if all_rates else 0

        return {
            "success": True,
            "from": from_currency,
            "to": to_currency,
            "start_date": start_date,
            "end_date": end_date,
            "rates": rates_by_date,
            "statistics": {
                "average": avg_rate,
                "min": min_rate,
                "max": max_rate,
                "data_points": len(all_rates)
            }
        }
    except Exception as e:
        raise ToolError(f"Failed to fetch rate trend: {str(e)}")


@mcp.resource("resource://currencies")
async def get_currency_list() -> str:
    """Provides a list of all supported currencies."""
    currencies = await client.get_currencies()
    return "\n".join([f"{code}: {name}" for code, name in currencies.items()])


@mcp.resource("resource://api-info")
def get_api_info() -> str:
    """Provides information about the Frankfurter API."""
    return """
Frankfurter API Information:
- Base URL: https://api.frankfurter.app
- Data Source: European Central Bank (ECB)
- Update Frequency: Daily around 16:00 CET
- Supported Currencies: 32+
- Historical Data: Available from 1999
- Rate Limits: None
- API Key: Not required
- Weekend/Holiday Data: Returns most recent business day
"""


def main():
    """Main entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
