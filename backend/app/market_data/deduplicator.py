"""Remove duplicate market candles safely."""

from app.market_data.schemas import MarketCandleCreate


class CandleDeduplicator:
    """Deduplicate candles using instrument, timeframe and open time."""

    @staticmethod
    def deduplicate(
        candles: list[MarketCandleCreate],
    ) -> list[MarketCandleCreate]:
        """Keep one candle for each unique candle identity."""

        unique: dict[
            tuple[int, str, object],
            MarketCandleCreate,
        ] = {}

        ordered = sorted(
            candles,
            key=lambda candle: (
                candle.open_time,
                candle.provider,
            ),
        )

        for candle in ordered:
            if candle.open_time.tzinfo is None:
                raise ValueError(
                    "Candle timestamps must be timezone-aware."
                )

            key = (
                candle.instrument_id,
                candle.timeframe.value,
                candle.open_time,
            )

            if key not in unique:
                unique[key] = candle

        return list(unique.values())

    @staticmethod
    def count_duplicates(
        candles: list[MarketCandleCreate],
    ) -> int:
        """Count duplicate candle identities."""

        identities = [
            (
                candle.instrument_id,
                candle.timeframe.value,
                candle.open_time,
            )
            for candle in candles
        ]

        return len(identities) - len(set(identities))
