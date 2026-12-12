
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class YangZhangVolatilityIndicator(TechnicalIndicator):
    """Calculates Yang-Zhang volatility using OHLC prices."""

    name = "yang_zhang_volatility"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        annualization_periods: int = 365,
    ):
        self.config = config or IndicatorConfig(period=20)
        self.annualization_periods = annualization_periods

        if self.config.period < 2:
            raise ValueError("Yang-Zhang period must be at least 2.")

        if annualization_periods < 1:
            raise ValueError("Annualization periods must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        window = candles[-(period + 1):]

        overnight_returns: list[float] = []
        open_close_returns: list[float] = []
        rogers_satchell_values: list[float] = []

        for index in range(1, len(window)):
            previous = window[index - 1]
            current = window[index]

            if any(
                price <= 0
                for price in (
                    previous.close,
                    current.open,
                    current.high,
                    current.low,
                    current.close,
                )
            ):
                raise ValueError(
                    "Yang-Zhang requires positive OHLC prices."
                )

            if current.high < max(current.open, current.close):
                raise ValueError("Invalid candle high.")

            if current.low > min(current.open, current.close):
                raise ValueError("Invalid candle low.")

            overnight_returns.append(
                math.log(float(current.open / previous.close))
            )

            open_close_returns.append(
                math.log(float(current.close / current.open))
            )

            rs = (
                math.log(float(current.high / current.close))
                * math.log(float(current.high / current.open))
                + math.log(float(current.low / current.close))
                * math.log(float(current.low / current.open))
            )

            rogers_satchell_values.append(rs)

        def sample_variance(values: list[float]) -> float:
            mean = sum(values) / len(values)
            return sum(
                (value - mean) ** 2 for value in values
            ) / (len(values) - 1)

        overnight_variance = sample_variance(overnight_returns)
        open_close_variance = sample_variance(open_close_returns)

        rs_variance = sum(
            rogers_satchell_values
        ) / period

        k = 0.34 / (
            1.34 + (period + 1) / (period - 1)
        )

        total_variance = (
            overnight_variance
            + k * open_close_variance
            + (1 - k) * rs_variance
        )

        volatility = (
            math.sqrt(max(total_variance, 0))
            * math.sqrt(self.annualization_periods)
            * 100
        )

        return [
            IndicatorValue(
                name="yang_zhang_volatility",
                value=Decimal(str(volatility)),
                timestamp=window[-1].timestamp,
                metadata={
                    "period": period,
                    "annualization_periods": self.annualization_periods,
                    "unit": "percentage",
                },
            )
      ]
          
