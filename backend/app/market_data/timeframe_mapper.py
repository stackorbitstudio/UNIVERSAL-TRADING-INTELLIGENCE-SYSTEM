"""Exchange-specific timeframe mapping."""

from app.market_data.schemas import Timeframe


class TimeframeMapper:
    """Map internal timeframes to exchange API intervals."""

    BINANCE_INTERVALS = {
        Timeframe.M1: "1m",
        Timeframe.M5: "5m",
        Timeframe.M15: "15m",
        Timeframe.M30: "30m",
        Timeframe.H1: "1h",
        Timeframe.H4: "4h",
        Timeframe.D1: "1d",
        Timeframe.W1: "1w",
    }

    # Coinbase Exchange supports 1m, 5m, 15m, 1h, 6h and 1d.
    # UTIS has no 6h timeframe, so H4 must not map to 21600 seconds.
    COINBASE_GRANULARITIES = {
        Timeframe.M1: 60,
        Timeframe.M5: 300,
        Timeframe.M15: 900,
        Timeframe.H1: 3600,
        Timeframe.D1: 86400,
    }

    KRAKEN_INTERVALS = {
        Timeframe.M1: 1,
        Timeframe.M5: 5,
        Timeframe.M15: 15,
        Timeframe.M30: 30,
        Timeframe.H1: 60,
        Timeframe.H4: 240,
        Timeframe.D1: 1440,
        Timeframe.W1: 10080,
    }

    @classmethod
    def map(
        cls,
        exchange: str,
        timeframe: Timeframe,
    ) -> str | int:
        """Return the exchange-specific timeframe value."""

        exchange_name = exchange.strip().lower()

        mappings = {
            "binance": cls.BINANCE_INTERVALS,
            "coinbase": cls.COINBASE_GRANULARITIES,
            "kraken": cls.KRAKEN_INTERVALS,
        }

        if exchange_name not in mappings:
            raise ValueError(
                f"Unsupported exchange: {exchange}"
            )

        mapping = mappings[exchange_name]

        if timeframe not in mapping:
            raise ValueError(
                f"{exchange_name} does not support "
                f"timeframe {timeframe.value}."
            )

        return mapping[timeframe]
