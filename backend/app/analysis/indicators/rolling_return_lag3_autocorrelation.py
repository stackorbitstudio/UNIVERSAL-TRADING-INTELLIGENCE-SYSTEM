
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnLag3AutocorrelationConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 5:
            raise ValueError("Period must be at least 5.")


class RollingReturnLag3AutocorrelationIndicator(TechnicalIndicator):
    """Calculates lag-3 autocorrelation of percentage returns."""

    name = "rolling_return_lag3_autocorrelation"

    def __init__(
        self,
        config: RollingReturnLag3AutocorrelationConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnLag3AutocorrelationConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        lag = 3
        results: list[IndicatorValue] = []

        if len(candles) < period + lag + 1:
            return results

        for end in range(period + lag, len(candles)):
            window = candles[end - period - lag:end + 1]

            returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    valid = False
                    break

                returns.append(
                    (current - previous) / previous
                )

            if not valid or len(returns) != period + lag:
                continue

            first = returns[:-lag]
            second = returns[lag:]

            first_mean = (
                sum(first, Decimal("0")) / Decimal(len(first))
            )
            second_mean = (
                sum(second, Decimal("0")) / Decimal(len(second))
            )

            covariance = sum(
                (first[index] - first_mean)
                * (second[index] - second_mean)
                for index in range(period)
            )

            first_variance = sum(
                (value - first_mean) ** 2 for value in first
            )

            second_variance = sum(
                (value - second_mean) ** 2 for value in second
            )

            denominator = (
                first_variance * second_variance
            ).sqrt()

            if denominator == Decimal("0"):
                continue

            correlation = covariance / denominator

            results.append(
                IndicatorValue(
                    name="rolling_return_lag3_autocorrelation",
                    timestamp=window[-1].timestamp,
                    value=correlation,
                )
            )

        return results
          
