# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a FastMCP-based MCP (Model Context Protocol) server that provides currency exchange rate information using the Frankfurter API. The server exposes tools for LLMs to query real-time and historical exchange rates, with special handling for JPY to KRW conversions (Korean display format).

**Tech Stack:**
- Language: Python
- Framework: FastMCP (https://gofastmcp.com)
- Package Manager: uv
- Communication: stdio (Standard Input/Output)
- External API: Frankfurter API (https://api.frankfurter.app)

## Project Status

This project is fully implemented and tested. All 4 MCP tools are functional and ready for use with Claude Desktop.

## Development Commands

### Project Setup
```bash
# Initialize uv project
uv init

# Install dependencies
uv add fastmcp httpx pydantic
uv add --dev pytest pytest-asyncio

# Run the MCP server
uv run frankfurter-mcp
```

### Testing
```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_api_client.py

# Run with verbose output
uv run pytest -v
```

## Architecture

### Module Structure
The codebase is organized into focused modules under `src/frankfurter_mcp/`:

- **server.py**: FastMCP server with 4 MCP tools and optional resources
  - `get_supported_currencies` - Lists all available currency codes
  - `get_latest_exchange_rate` - Fetches current exchange rates with purchasing power examples (hybrid approach)
  - `get_historical_exchange_rate` - Retrieves rates for specific dates
  - `get_exchange_rate_trend` - Analyzes rate trends over date ranges

- **api_client.py**: Async HTTP client wrapping Frankfurter API
  - All methods use httpx.AsyncClient
  - 30-second timeout for API calls
  - Error handling for network and API failures

- **models.py**: Pydantic models for API responses
  - Type validation for all API responses
  - Models: `LatestRateResponse`, `HistoricalRateResponse`, `TimeSeriesResponse`

- **utils.py**: Utility functions
  - `convert_to_korean_format(jpy_rate)` - Converts 1 JPY rate to 100 JPY basis
  - `validate_date_format(date_str)` - Validates YYYY-MM-DD format
  - `validate_date_range(start, end)` - Ensures start <= end

### Key Design Patterns

**Korean JPY Display Format**: The Frankfurter API returns rates as "1 JPY = X KRW", but Korean convention uses "100 JPY = X KRW". All tools accept a `show_korean_format` boolean parameter. When true for JPY→KRW conversions, multiply the rate by 100.

**Date Handling**: Frankfurter API only has business day data. Weekend/holiday requests automatically return the most recent business day rate. Data is available from 1999 onwards.

**Error Handling**: Use FastMCP's `ToolError` exception for all tool failures. Provide clear error messages including what went wrong and any user-correctable issues.

**Hybrid Purchasing Power Examples**: The `get_latest_exchange_rate` tool provides purchasing power examples using a hybrid approach:

1. **Foreign currency → KRW**: Server provides exact Korean item prices from built-in data (2025년 1월 기준). Prices are sourced from official company websites and Seoul city public rates. The tool intelligently selects 3 items across different price ranges that can be purchased with the given amount.

2. **KRW → Foreign currency** or **Foreign → Foreign**: The server returns an instruction for AI to provide purchasing power examples using its knowledge. AI should mention specific items with approximate prices (e.g., "Big Mac $5.69 x12").

All responses include `price_data_date` field indicating the baseline date of pricing information (either "2025년 1월" for server data or AI knowledge cutoff).

## Frankfurter API Key Details

- **Base URL**: https://api.frankfurter.app
- **No API Key Required**: Free to use, no authentication needed
- **No Rate Limits**: Unlimited requests
- **Update Schedule**: Daily at ~16:00 CET
- **Supported Currencies**: 32 currencies including JPY and KRW
- **Historical Data**: Available from 1999 to present

### API Endpoints
- `GET /currencies` - List supported currencies
- `GET /latest?from=JPY&to=KRW` - Latest rates
- `GET /2025-11-15?from=JPY&to=KRW` - Specific date
- `GET /2025-11-14..2025-11-21?from=JPY&to=KRW` - Time series

## Claude Desktop Integration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "frankfurter": {
      "command": "/Users/sena/.local/bin/uv",
      "args": [
        "--directory",
        "/Users/sena/Projects/AI-Agent/currency-exchange-agent",
        "run",
        "frankfurter-mcp"
      ]
    }
  }
}
```

**Note**: Use the full path to `uv` (e.g., `/Users/sena/.local/bin/uv`) because Claude Desktop (GUI app) doesn't inherit terminal PATH environment variables. Find your uv path with `which uv`.

## Implementation Notes

**Entry Point**: The `pyproject.toml` should define `frankfurter-mcp = "frankfurter_mcp.server:main"` as the script entry point. The main() function calls `mcp.run()` which defaults to stdio transport.

**Testing Strategy**: Write unit tests for utilities and API client, plus integration tests that verify tools are registered correctly. Use pytest-asyncio for async test support.

**Type Annotations**: Use Pydantic Field with Annotated types for all tool parameters. This provides automatic validation and generates better tool descriptions for the LLM.

**Resource vs Tool**: Resources are for static information that rarely changes (like currency lists). Tools are for dynamic queries that depend on parameters. This project implements tools for all currency data since exchange rates change daily.
