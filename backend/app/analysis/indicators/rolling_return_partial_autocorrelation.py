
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
class RollingReturnPartialAutocorrelationConfig(IndicatorConfig):
    period: int = 30

    def __post_init__(self) -> None:
        if self.period < 5:
            raise ValueError("Period must be at least 5.")


class RollingReturnPartialAutocorrelationIndicator(TechnicalIndicator):
    """Calculates lag-1 partial autocorrelation of percentage returns."""

    name = "rolling_return_partial_autocorrelation"

    def __init__(
        self,
        config: RollingReturnPartialAutocorrelationConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnPartialAutocorrelationConfig()

    @staticmethod
    def _correlation(
        first: list[Decimal],
        second: list[Decimal],
    ) -> Decimal | None:
        if len(first) != len(second) or len(first) < 2:
            return None

        first_mean = sum(first, Decimal("0")) / Decimal(len(first))
        second_mean = sum(second, Decimal("0")) / Decimal(len(second))

        covariance = sum(
            (first[i] - first_mean) * (second[i] - second_mean)
            for i in range(len(first))
        )

        first_variance = sum(
            (value - first_mean) ** 2 for value in first
        )
        second_variance = sum(
            (value - second_mean) ** 2 for value in second
        )

        denominator = (first_variance * second_variance).sqrt()

        if denominator == Decimal("0"):
            return None

        return covariance / denominator

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 3:
            return results

        for end in range(period + 2, len(candles)):
            window = candles[end - period - 2:end + 1]

            returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    valid = False
                    break

                returns.append((current - previous) / previous)

            if not valid or len(returns) != period + 2:
                continue

            lag_one = self._correlation(
                returns[:-1],
                returns[1:],
            )

            lag_two = self._correlation(
                returns[:-2],
                returns[2:],
            )

            if lag_one is None or lag_two is None:
                continue

            denominator = Decimal("1") - lag_one ** 2

            if denominator == Decimal("0"):
                continue

            partial = (
                lag_two - lag_one ** 2
            ) / denominator

            results.append(
                IndicatorValue(
                    name="rolling_return_partial_autocorrelation",
                    timestamp=window[-1].timestamp,
                    value=partial,
                )
            )

        return results
      
