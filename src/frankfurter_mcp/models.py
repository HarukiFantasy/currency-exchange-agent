"""Pydantic models for Frankfurter API responses."""

from pydantic import BaseModel, Field
from typing import Dict


class LatestRateResponse(BaseModel):
    """Response model for latest exchange rate."""

    amount: float = Field(description="Base amount (typically 1.0)")
    base: str = Field(description="Base currency code")
    date: str = Field(description="Rate date in YYYY-MM-DD format")
    rates: Dict[str, float] = Field(description="Exchange rates for target currencies")


class HistoricalRateResponse(BaseModel):
    """Response model for historical exchange rate."""

    amount: float = Field(description="Base amount (typically 1.0)")
    base: str = Field(description="Base currency code")
    date: str = Field(description="Rate date in YYYY-MM-DD format")
    rates: Dict[str, float] = Field(description="Exchange rates for target currencies")


class TimeSeriesResponse(BaseModel):
    """Response model for time series exchange rates."""

    amount: float = Field(description="Base amount (typically 1.0)")
    base: str = Field(description="Base currency code")
    start_date: str = Field(description="Start date in YYYY-MM-DD format")
    end_date: str = Field(description="End date in YYYY-MM-DD format")
    rates: Dict[str, Dict[str, float]] = Field(
        description="Exchange rates by date, where each date maps to currency rates"
    )
