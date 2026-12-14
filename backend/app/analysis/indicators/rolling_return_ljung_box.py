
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
class RollingReturnLjungBoxConfig(IndicatorConfig):
    period: int = 50
    max_lag: int = 5

    def __post_init__(self) -> None:
        if self.period < 10:
            raise ValueError("Period must be at least 10.")
        if self.max_lag < 1:
            raise ValueError("Max lag must be at least 1.")
        if self.max_lag >= self.period:
            raise ValueError("Max lag must be smaller than period.")


class RollingReturnLjungBoxIndicator(TechnicalIndicator):
    """Calculates the Ljung-Box Q statistic for rolling returns."""

    name = "rolling_return_ljung_box"

    def __init__(
        self,
        config: RollingReturnLjungBoxConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnLjungBoxConfig()

    @staticmethod
    def _autocorrelation(
        values: list[Decimal],
        lag: int,
        mean: Decimal,
        denominator: Decimal,
    ) -> Decimal | None:
        if lag <= 0 or lag >= len(values) or denominator == 0:
            return None

        numerator = sum(
            (values[index] - mean)
            * (values[index - lag] - mean)
            for index in range(lag, len(values))
        )

        return numerator / denominator

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        max_lag = self.config.max_lag
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]
            returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    valid = False
                    break

                returns.append((current - previous) / previous)

            if not valid or len(returns) != period:
                continue

            mean = sum(returns, Decimal("0")) / Decimal(period)

            denominator = sum(
                (value - mean) ** 2 for value in returns
            )

            if denominator == 0:
                continue

            statistic = Decimal("0")

            for lag in range(1, max_lag + 1):
                correlation = self._autocorrelation(
                    returns,
                    lag,
                    mean,
                    denominator,
                )

                if correlation is None:
                    valid = False
                    break

                statistic += (
                    correlation ** 2
                    / Decimal(period - lag)
                )

            if not valid:
                continue

            statistic *= Decimal(period) * Decimal(period + 2)

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=statistic,
                )
            )

        return results
