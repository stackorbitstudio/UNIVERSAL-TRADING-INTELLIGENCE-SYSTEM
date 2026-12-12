
"""Moving Average Convergence Divergence indicator."""

from decimal import Decimal

from app.analysis.indicators.base import TechnicalIndicator
from app.analysis.models import AnalysisInput, IndicatorValue


class MACDIndicator(TechnicalIndicator):
    """Calculate MACD line, signal line, and histogram."""

    def __init__(
        self,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9,
    ) -> None:
        if fast_period < 1 or slow_period < 1:
            raise ValueError("EMA periods must be positive.")

        if signal_period < 1:
            raise ValueError("Signal period must be positive.")

        if fast_period >= slow_period:
            raise ValueError(
                "Fast period must be smaller than slow period."
            )

        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period

    @property
    def name(self) -> str:
        return "macd"

    @staticmethod
    def _ema(
        values: list[Decimal],
        period: int,
    ) -> list[Decimal | None]:
        """Calculate EMA with an SMA seed."""

        output: list[Decimal | None] = [None] * len(values)

        if len(values) < period:
            return output

        multiplier = Decimal("2") / Decimal(period + 1)

        current = (
            sum(values[:period], Decimal("0"))
            / Decimal(period)
        )

        output[period - 1] = current

        for index in range(period, len(values)):
            current = (
                (values[index] - current) * multiplier
            ) + current

            output[index] = current

        return output

    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate MACD components."""

        closes = [
            candle.close for candle in data.candles
        ]

        if len(closes) < self.slow_period + self.signal_period - 1:
            raise ValueError(
                "Insufficient candles for MACD calculation."
            )

        fast_ema = self._ema(closes, self.fast_period)
        slow_ema = self._ema(closes, self.slow_period)

        macd_values: list[Decimal] = []
        macd_indexes: list[int] = []

        for index in range(len(closes)):
            fast = fast_ema[index]
            slow = slow_ema[index]

            if fast is None or slow is None:
                continue

            macd_values.append(fast - slow)
            macd_indexes.append(index)

        signal_values = self._ema(
            macd_values,
            self.signal_period,
        )

        results: list[IndicatorValue] = []

        for index, macd_line in enumerate(macd_values):
            signal_line = signal_values[index]

            if signal_line is None:
                continue

            candle_index = macd_indexes[index]
            timestamp = data.candles[candle_index].timestamp

            histogram = macd_line - signal_line

            parameters = (
                ("fast_period", str(self.fast_period)),
                ("slow_period", str(self.slow_period)),
                ("signal_period", str(self.signal_period)),
            )

            results.extend(
                [
                    IndicatorValue(
                        name="macd_line",
                        value=macd_line,
                        timestamp=timestamp,
                        parameters=parameters,
                    ),
                    IndicatorValue(
                        name="macd_signal",
                        value=signal_line,
                        timestamp=timestamp,
                        parameters=parameters,
                    ),
                    IndicatorValue(
                        name="macd_histogram",
                        value=histogram,
                        timestamp=timestamp,
                        parameters=parameters,
                    ),
                ]
            )

        return results
          
