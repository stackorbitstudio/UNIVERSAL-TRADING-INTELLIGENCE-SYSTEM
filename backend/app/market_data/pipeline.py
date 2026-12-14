"""Orchestrate multi-exchange market-data collection."""

import asyncio
import logging
from dataclasses import dataclass

from app.market_data.aggregator import (
    AggregatedPrice,
    MarketDataAggregator,
)
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.quality import (
    MarketDataQualityValidator,
)
from app.market_data.rate_limiter import (
    AsyncRateLimiter,
    RateLimitConfig,
)
from app.market_data.providers.symbol_mapper import SymbolMapper
from app.market_data.schemas import MarketTickerData


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PipelineResult:
    """Result of a complete multi-exchange collection cycle."""

    symbol: str
    successful_providers: tuple[str, ...]
    failed_providers: dict[str, str]
    aggregated_price: AggregatedPrice | None

    @property
    def is_successful(self) -> bool:
        return self.aggregated_price is not None


class MarketDataPipeline:
    """Collect, validate, and aggregate exchange ticker data."""

    def __init__(
        self,
        registry: ProviderRegistry = provider_registry,
        symbol_mapper: SymbolMapper | None = None,
        aggregator: MarketDataAggregator | None = None,
        validator: MarketDataQualityValidator | None = None,
        rate_limiter: AsyncRateLimiter | None = None,
    ) -> None:
        self.registry = registry
        self.symbol_mapper = symbol_mapper or SymbolMapper()
        self.aggregator = aggregator or MarketDataAggregator()
        self.validator = validator or MarketDataQualityValidator()

        self.rate_limiter = (
            rate_limiter
            or AsyncRateLimiter(
                RateLimitConfig(
                    max_requests=5,
                    window_seconds=1.0,
                )
            )
        )

    async def collect(
        self,
        instrument_id: int,
        symbol: str,
    ) -> PipelineResult:
        """Collect ticker data from every registered provider."""

        providers = self.registry.list_providers()

        if not providers:
            raise RuntimeError(
                "No market-data providers are registered."
            )

        normalized_symbol = (
            self.symbol_mapper.normalize_symbol(symbol)
            if hasattr(self.symbol_mapper, "normalize_symbol")
            else symbol.upper()
        )

        successful: list[str] = []
        failed: dict[str, str] = {}
        tickers = []

        async def fetch(
            name: str,
            provider: object,
        ) -> None:
            try:
                mapped = self.symbol_mapper.map_symbol(
                    name,
                    normalized_symbol,
                )

                async with self.rate_limiter:
                    ticker = await provider.fetch_ticker(
                        instrument_id,
                        mapped.exchange_symbol,
                    )

                quality = self.validator.validate_ticker(ticker)

                if not quality.is_valid:
                    raise ValueError(
                        "; ".join(quality.errors)
                    )

                tickers.append(
                    _TickerResult(
                        provider=name,
                        ticker=ticker,
                        quality=quality,
                    )
                )

                successful.append(name)

            except Exception as exc:
                logger.exception(
                    "Market-data collection failed for %s",
                    name,
                )
                failed[name] = str(exc)

        await asyncio.gather(
            *(
                fetch(name, provider)
                for name, provider in providers.items()
            )
        )

        aggregated_price = None

        if tickers:
            try:
                aggregated_price = self.aggregator.aggregate_tickers(
                    normalized_symbol,
                    tickers,
                )
            except Exception as exc:
                logger.exception(
                    "Market-data aggregation failed."
                )
                failed["aggregation"] = str(exc)

        return PipelineResult(
            symbol=normalized_symbol,
            successful_providers=tuple(sorted(successful)),
            failed_providers=failed,
            aggregated_price=aggregated_price,
        )


@dataclass(frozen=True)
class _TickerResult:
    """Internal adapter for aggregation input."""

    provider: str
    ticker: MarketTickerData
    quality: object
