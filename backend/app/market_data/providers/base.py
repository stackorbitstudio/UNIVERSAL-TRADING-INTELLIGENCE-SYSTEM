
"""Abstract interface for all UTIS market-data providers."""

from abc import ABC, abstractmethod
from datetime import datetime

from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
)


class MarketDataProvider(ABC):
    """Common contract that every market-data provider must implement."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the unique provider name."""
        raise NotImplementedError

    @abstractmethod
    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        """Fetch the latest available market quote."""
        raise NotImplementedError

    @abstractmethod
    async def fetch_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[MarketCandleCreate]:
        """Fetch historical or recent OHLCV candles."""
        raise NotImplementedError

    @abstractmethod
    async def close(self) -> None:
        """Release provider resources and network connections."""
        raise NotImplementedError
  
