
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CoppockCurveIndicator(TechnicalIndicator):
    """Calculates the Coppock Curve using weighted moving average."""

    name = "coppock_curve"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        long_roc_period: int = 14,
        short_roc_period: int = 11,
        wma_period: int = 10,
    ):
        self.config = config or IndicatorConfig(period=wma_period)
        self.long_roc_period = long_roc_period
        self.short_roc_period = short_roc_period
        self.wma_period = wma_period

        if min(long_roc_period, short_roc_period, wma_period) < 1:
            raise ValueError("All Coppock periods must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = max(
            self.long_roc_period,
            self.short_roc_period,
        ) + self.wma_period

        require_candles(candles, required)

        combined_roc: list[Decimal] = []

        for index in range(
            max(self.long_roc_period, self.short_roc_period),
            len(candles),
        ):
            current_close = candles[index].close
            long_close = candles[index - self.long_roc_period].close
            short_close = candles[index - self.short_roc_period].close

            if long_close == 0 or short_close == 0:
                raise ValueError("Close price cannot be zero.")

            long_roc = (
                (current_close - long_close)
                / long_close
            ) * Decimal("100")

            short_roc = (
                (current_close - short_close)
                / short_close
            ) * Decimal("100")

            combined_roc.append(long_roc + short_roc)

        if len(combined_roc) < self.wma_period:
            raise ValueError("Insufficient data for Coppock Curve.")

        recent = combined_roc[-self.wma_period:]
        denominator = Decimal(
            self.wma_period * (self.wma_period + 1) // 2
        )

        weighted_sum = sum(
            (
                value * Decimal(weight)
                for weight, value in enumerate(recent, start=1)
            ),
            Decimal("0"),
        )

        coppock_value = weighted_sum / denominator

        return [
            IndicatorValue(
                name="coppock_curve",
                value=coppock_value,
                timestamp=candles[-1].timestamp,
                metadata={
                    "long_roc_period": self.long_roc_period,
                    "short_roc_period": self.short_roc_period,
                    "wma_period": self.wma_period,
                },
            )
               ]
          
