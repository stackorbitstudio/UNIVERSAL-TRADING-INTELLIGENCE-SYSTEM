
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class VolatilityRegimeIndicator(TechnicalIndicator):
    """Classifies current volatility relative to historical volatility."""

    name = "volatility_regime"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        baseline_period: int = 50,
        low_threshold: Decimal = Decimal("0.75"),
        high_threshold: Decimal = Decimal("1.50"),
    ):
        self.config = config or IndicatorConfig(period=14)
        self.baseline_period = baseline_period
        self.low_threshold = low_threshold
        self.high_threshold = high_threshold

        if self.config.period < 2 or baseline_period < 2:
            raise ValueError("Periods must be at least 2.")

        if low_threshold <= 0 or high_threshold <= low_threshold:
            raise ValueError("Invalid volatility thresholds.")

    @staticmethod
    def _true_range(
        current: OHLCV,
        previous: OHLCV,
    ) -> Decimal:
        return max(
            current.high - current.low,
            abs(current.high - previous.close),
            abs(current.low - previous.close),
        )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        baseline = self.baseline_period

        require_candles(candles, period + baseline + 1)

        ranges = [
            self._true_range(candles[index], candles[index - 1])
            for index in range(1, len(candles))
        ]

        current_ranges = ranges[-period:]
        baseline_ranges = ranges[-(period + baseline):-period]

        current_volatility = (
            sum(current_ranges, Decimal("0"))
            / Decimal(period)
        )

        baseline_volatility = (
            sum(baseline_ranges, Decimal("0"))
            / Decimal(len(baseline_ranges))
        )

        if baseline_volatility == 0:
            ratio = Decimal("0")
        else:
            ratio = current_volatility / baseline_volatility

        if ratio < self.low_threshold:
            regime = "LOW"
        elif ratio >= self.high_threshold:
            regime = "HIGH"
        else:
            regime = "NORMAL"

        return [
            IndicatorValue(
                name="volatility_regime",
                value=ratio,
                timestamp=candles[-1].timestamp,
                metadata={
                    "regime": regime,
                    "current_volatility": str(current_volatility),
                    "baseline_volatility": str(baseline_volatility),
                    "low_threshold": str(self.low_threshold),
                    "high_threshold": str(self.high_threshold),
                    "period": period,
                    "baseline_period": baseline,
                },
            )
      ]
      
