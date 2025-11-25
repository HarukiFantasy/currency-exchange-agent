"""Frankfurter API client for fetching currency exchange rates."""

import httpx
from typing import Dict, List, Optional


class FrankfurterClient:
    """Async HTTP client for the Frankfurter API."""

    BASE_URL = "https://api.frankfurter.app"
    TIMEOUT = 30.0  # seconds

    def __init__(self):
        """Initialize the Frankfurter API client."""
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        """Async context manager entry."""
        self._client = httpx.AsyncClient(timeout=self.TIMEOUT)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()

    def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.TIMEOUT)
        return self._client

    async def get_currencies(self) -> Dict[str, str]:
        """
        Get list of all supported currencies.

        Returns:
            Dictionary mapping currency codes to full names.
            Example: {"USD": "United States Dollar", "EUR": "Euro"}

        Raises:
            httpx.HTTPError: If the API request fails.
        """
        client = self._get_client()
        try:
            response = await client.get(f"{self.BASE_URL}/currencies")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise httpx.HTTPError(f"Failed to fetch currencies: {str(e)}") from e

    async def get_latest_rate(
        self,
        from_currency: str,
        to_currencies: Optional[List[str]] = None
    ) -> Dict:
        """
        Get latest exchange rates.

        Args:
            from_currency: Base currency code (e.g., "USD", "JPY")
            to_currencies: List of target currency codes. If None, returns all rates.

        Returns:
            Dictionary containing rate data with keys: amount, base, date, rates

        Raises:
            httpx.HTTPError: If the API request fails.
        """
        client = self._get_client()
        params = {"from": from_currency}
        if to_currencies:
            params["to"] = ",".join(to_currencies)

        try:
            response = await client.get(f"{self.BASE_URL}/latest", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise httpx.HTTPError(f"Failed to fetch latest rate: {str(e)}") from e

    async def get_historical_rate(
        self,
        date: str,
        from_currency: str,
        to_currencies: Optional[List[str]] = None
    ) -> Dict:
        """
        Get exchange rates for a specific date.

        Args:
            date: Date in YYYY-MM-DD format
            from_currency: Base currency code
            to_currencies: List of target currency codes. If None, returns all rates.

        Returns:
            Dictionary containing rate data with keys: amount, base, date, rates

        Raises:
            httpx.HTTPError: If the API request fails.
        """
        client = self._get_client()
        params = {"from": from_currency}
        if to_currencies:
            params["to"] = ",".join(to_currencies)

        try:
            response = await client.get(f"{self.BASE_URL}/{date}", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise httpx.HTTPError(f"Failed to fetch historical rate: {str(e)}") from e

    async def get_time_series(
        self,
        start_date: str,
        end_date: str,
        from_currency: str,
        to_currencies: Optional[List[str]] = None
    ) -> Dict:
        """
        Get exchange rate time series data.

        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            from_currency: Base currency code
            to_currencies: List of target currency codes. If None, returns all rates.

        Returns:
            Dictionary containing rate data with keys: amount, base, start_date, end_date, rates

        Raises:
            httpx.HTTPError: If the API request fails.
        """
        client = self._get_client()
        params = {"from": from_currency}
        if to_currencies:
            params["to"] = ",".join(to_currencies)

        try:
            response = await client.get(
                f"{self.BASE_URL}/{start_date}..{end_date}",
                params=params
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise httpx.HTTPError(f"Failed to fetch time series: {str(e)}") from e

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
