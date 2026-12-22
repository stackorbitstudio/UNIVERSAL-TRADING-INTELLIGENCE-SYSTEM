
"""Market-data collection service."""

import asyncio
from dataclasses import dataclass
from datetime import datetime

from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.symbol_mapper import SymbolMapper
from app.market_data.quality import (
    MarketDataQualityValidator,
    QualityResult,
)
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
)


@dataclass(frozen=True)
class TickerCollectionResult:
    """Ticker data and its validation result."""

    provider: str
    ticker: MarketTickerData | None
    quality: QualityResult | None
    error: str | None


@dataclass(frozen=True)
class CandleCollectionResult:
    """Candle data and its validation result."""

    provider: str
    candles: tuple[MarketCandleCreate, ...]
    quality: QualityResult | None
    error: str | None


class MarketDataCollector:
    """Collect and validate data from registered providers."""

    def __init__(
        self,
        registry: ProviderRegistry = provider_registry,
        validator: MarketDataQualityValidator | None = None,
        symbol_mapper: SymbolMapper | None = None,
    ) -> None:
        self.registry = registry
        self.validator = (
            validator or MarketDataQualityValidator()
        )
        self.symbol_mapper = symbol_mapper or SymbolMapper()

    def _provider_symbol(
        self,
        provider_name: str,
        symbol: str,
    ) -> str:
        """Return the symbol format required by a provider."""

        name = provider_name.strip().lower()

        if name in self.symbol_mapper.SUPPORTED_EXCHANGES:
            mapped = self.symbol_mapper.map_symbol(
                name,
                symbol,
            )
            return mapped.exchange_symbol

        # Preserve compatibility for custom and test providers.
        return symbol

    async def collect_tickers(
        self,
        instrument_id: int,
        symbol: str,
    ) -> list[TickerCollectionResult]:
        """Fetch and validate tickers from registered providers."""

        providers = self.registry.list_providers()

        async def collect(
            name: str,
            provider: object,
        ) -> TickerCollectionResult:
            try:
                exchange_symbol = self._provider_symbol(
                    name,
                    symbol,
                )

                ticker = await provider.fetch_ticker(
                    instrument_id,
                    exchange_symbol,
                )

                quality = self.validator.validate_ticker(ticker)

                return TickerCollectionResult(
                    provider=name,
                    ticker=ticker if quality.is_valid else None,
                    quality=quality,
                    error=(
                        None
                        if quality.is_valid
                        else "; ".join(quality.errors)
                    ),
                )

            except Exception as exc:
                return TickerCollectionResult(
                    provider=name,
                    ticker=None,
                    quality=None,
                    error=str(exc),
                )

        return await asyncio.gather(
            *(
                collect(name, provider)
                for name, provider in providers.items()
            )
        )

    async def collect_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[CandleCollectionResult]:
        """Fetch and validate candles from registered providers."""

        providers = self.registry.list_providers()

        async def collect(
            name: str,
            provider: object,
        ) -> CandleCollectionResult:
            try:
                exchange_symbol = self._provider_symbol(
                    name,
                    symbol,
                )

                candles = await provider.fetch_candles(
                    instrument_id=instrument_id,
                    symbol=exchange_symbol,
                    timeframe=timeframe,
                    start_time=start_time,
                    end_time=end_time,
                    limit=limit,
                )

                quality = self.validator.validate_candles(candles)

                return CandleCollectionResult(
                    provider=name,
                    candles=(
                        tuple(candles)
                        if quality.is_valid
                        else ()
                    ),
                    quality=quality,
                    error=(
                        None
                        if quality.is_valid
                        else "; ".join(quality.errors)
                    ),
                )

            except Exception as exc:
                return CandleCollectionResult(
                    provider=name,
                    candles=(),
                    quality=None,
                    error=str(exc),
                )

        return await asyncio.gather(
            *(
                collect(name, provider)
                for name, provider in providers.items()
            )
        )
        
