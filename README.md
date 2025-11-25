# Frankfurter MCP Server

MCP (Model Context Protocol) server providing real-time and historical currency exchange rate information using the [Frankfurter API](https://frankfurter.dev).

## Features

### 🛠️ Tools (4)

1. **get_supported_currencies** - Get list of all supported currencies
2. **get_latest_exchange_rate** - Fetch current exchange rates with purchasing power examples (hybrid approach)
3. **get_historical_exchange_rate** - Get exchange rates for specific dates
4. **get_exchange_rate_trend** - Analyze exchange rate trends over date ranges

### 📊 Special Features

- **Korean JPY Display Format**: For JPY→KRW conversions, optionally display rates per 100 JPY (Korean convention) instead of per 1 JPY
- **Automatic Business Day Handling**: Weekend/holiday dates automatically return the most recent business day rate
- **Statistical Analysis**: Trend queries include average, min, max, and data point counts
- **Hybrid Purchasing Power Examples**:
  - **Foreign → KRW**: Server provides exact Korean item prices (2025년 1월 기준, from official sources)
  - **KRW → Foreign / Foreign → Foreign**: AI provides purchasing power examples using its knowledge (2025년 1월 baseline)
  - All responses include `price_data_date` field for transparency

### 📦 Resources (2)

1. **resource://currencies** - Static list of all supported currencies
2. **resource://api-info** - Information about the Frankfurter API

## Installation

### Prerequisites

- Python 3.13 or higher
- [uv](https://docs.astral.sh/uv/) package manager

### Setup

1. Clone the repository:
```bash
cd /Users/sena/Projects/AI-Agent/currency-exchange-agent
```

2. Install dependencies:
```bash
uv sync
```

3. Install the package:
```bash
uv pip install -e .
```

## Usage

### Local Testing

Run the MCP server directly:
```bash
uv run frankfurter-mcp
```

### Claude Desktop Integration

Add to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "frankfurter": {
      "command": "/path/to/.local/bin/uv",
      "args": [
        "--directory",
        "/path/to/currency-exchange-agent",
        "run",
        "frankfurter-mcp"
      ]
    }
  }
}
```

**Important**: Use the full path to `uv` (find with `which uv`) because Claude Desktop doesn't inherit terminal PATH.

After updating the config, restart Claude Desktop (Cmd+Q to fully quit, then reopen).

## Example Prompts

Once integrated with Claude Desktop, try these prompts:

- "What's the current JPY to KRW exchange rate?"
- "Show me 100 yen in Korean won" (uses Korean format)
- "What was the USD to EUR rate on 2025-11-15?"
- "Analyze the JPY/KRW exchange rate trend over the last 7 days"
- "Which currencies are supported?"
- "100달러면 한국에서 뭘 살 수 있어?" (What can I buy in Korea with 100 USD?)
- "10만원이면 미국에서 뭘 살 수 있어?" (What can I buy in the US with 100,000 KRW?)
- "100유로는 일본에서 뭘 살 수 있어?" (What can I buy in Japan with 100 EUR?)

## Development

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run specific test file
uv run pytest tests/test_api_client.py -v
```

### Project Structure

```
currency-exchange-agent/
├── src/
│   └── frankfurter_mcp/
│       ├── __init__.py
│       ├── server.py           # FastMCP server with 4 tools
│       ├── api_client.py       # Frankfurter API async client
│       ├── models.py           # Pydantic data models
│       └── utils.py            # Utility functions
├── tests/
│   ├── test_server.py          # Server integration tests
│   ├── test_api_client.py      # API client tests
│   └── test_utils.py           # Utility function tests
├── pyproject.toml
├── CLAUDE.md                   # Claude Code guidance
└── README.md                   # This file
```

## API Information

- **Base URL**: https://api.frankfurter.app
- **Data Source**: European Central Bank (ECB)
- **Update Frequency**: Daily around 16:00 CET
- **Supported Currencies**: 32+ (including JPY and KRW)
- **Historical Data**: Available from 1999
- **Rate Limits**: None
- **API Key**: Not required

## Tech Stack

- **Language**: Python 3.13
- **Framework**: [FastMCP](https://gofastmcp.com)
- **HTTP Client**: httpx (async)
- **Validation**: Pydantic
- **Package Manager**: uv
- **Testing**: pytest + pytest-asyncio

## License

This project is built on top of the free Frankfurter API provided by the European Central Bank.

## Version

Current version: 0.1.0
