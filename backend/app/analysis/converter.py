
"""Convert market data candles into analysis input models."""

from app.analysis.models import AnalysisInput, OHLCV
from app.market_data.history_dataset import HistoricalDataset


class AnalysisDataConverter:
    """Convert historical market datasets for analysis."""

    def convert(
        self,
        dataset: HistoricalDataset,
        symbol: str,
        market: str,
    ) -> AnalysisInput:
        """Create validated analysis input from a historical dataset."""

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not market.strip():
            raise ValueError("Market cannot be empty.")

        candles = tuple(
            OHLCV(
                timestamp=candle.open_time,
                open=candle.open,
                high=candle.high,
                low=candle.low,
                close=candle.close,
                volume=candle.volume,
            )
            for candle in dataset.candles
        )

        if not candles:
            raise ValueError(
                "Cannot convert an empty historical dataset."
            )

        return AnalysisInput(
            instrument_id=dataset.instrument_id,
            symbol=symbol.strip().upper(),
            market=market.strip().lower(),
            timeframe=dataset.timeframe.value,
            candles=candles,
      )
      
