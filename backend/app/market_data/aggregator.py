"""Aggregate market prices from multiple exchanges."""

from dataclasses import dataclass
from decimal import Decimal
from statistics import median

from app.market_data.collector import TickerCollectionResult


@dataclass(frozen=True)
class AggregatedPrice:
    """Combined price information from multiple providers."""

    instrument_id: int
    symbol: str
    last_price: Decimal
    bid_price: Decimal | None
    ask_price: Decimal | None
    volume: Decimal | None
    provider_count: int
    providers: tuple[str, ...]
    price_spread_percent: Decimal


class MarketDataAggregator:
    """Combine valid ticker observations from multiple providers."""

    def aggregate_tickers(
        self,
        symbol: str,
        results: list[TickerCollectionResult],
    ) -> AggregatedPrice:
        """Calculate aggregate prices without inventing missing values."""

        valid_results = [
            result
            for result in results
            if (
                result.ticker is not None
                and result.quality is not None
                and result.quality.is_valid
            )
        ]

        if not valid_results:
            raise ValueError(
                "No valid ticker data is available for aggregation."
            )

        instrument_ids = {
            result.ticker.instrument_id
            for result in valid_results
        }

        if len(instrument_ids) != 1:
            raise ValueError(
                "Ticker results contain different instrument IDs."
            )

        tickers = [
            result.ticker
            for result in valid_results
        ]

        last_prices = [
            ticker.last_price
            for ticker in tickers
        ]

        bid_prices = [
            ticker.bid_price
            for ticker in tickers
            if ticker.bid_price is not None
        ]

        ask_prices = [
            ticker.ask_price
            for ticker in tickers
            if ticker.ask_price is not None
        ]

        volumes = [
            ticker.volume
            for ticker in tickers
            if ticker.volume is not None
        ]

        median_last = Decimal(str(median(last_prices)))

        median_bid = (
            Decimal(str(median(bid_prices)))
            if bid_prices
            else None
        )

        median_ask = (
            Decimal(str(median(ask_prices)))
            if ask_prices
            else None
        )

        total_volume = (
            sum(volumes, Decimal("0"))
            if volumes
            else None
        )

        lowest_price = min(last_prices)
        highest_price = max(last_prices)

        spread_percent = (
            (highest_price - lowest_price)
            / median_last
            * Decimal("100")
        )

        return AggregatedPrice(
            instrument_id=next(iter(instrument_ids)),
            symbol=symbol.strip().upper(),
            last_price=median_last,
            bid_price=median_bid,
            ask_price=median_ask,
            volume=total_volume,
            provider_count=len(valid_results),
            providers=tuple(
                sorted(
                    result.provider
                    for result in valid_results
                )
            ),
            price_spread_percent=spread_percent,
        )
