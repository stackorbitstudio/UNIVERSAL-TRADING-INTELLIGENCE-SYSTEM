
from dataclasses import dataclass
from decimal import Decimal
from math import sqrt
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnRunsTestConfig(IndicatorConfig):
    period: int = 50

    def __post_init__(self) -> None:
        if self.period < 10:
            raise ValueError("Period must be at least 10.")


class RollingReturnRunsTestIndicator(TechnicalIndicator):
    """Calculates the standardized runs-test statistic for returns."""

    name = "rolling_return_runs_test"

    def __init__(
        self,
        config: RollingReturnRunsTestConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnRunsTestConfig()

    @staticmethod
    def _calculate_z_score(
        returns: list[Decimal],
    ) -> Decimal | None:
        positive = sum(value > 0 for value in returns)
        negative = sum(value < 0 for value in returns)

        total = positive + negative

        if positive == 0 or negative == 0 or total < 2:
            return None

        signs = [
            1 if value > 0 else -1
            for value in returns
            if value != 0
        ]

        runs = 1 + sum(
            signs[index] != signs[index - 1]
            for index in range(1, len(signs))
        )

        expected = (
            Decimal("1")
            + Decimal(2 * positive * negative) / Decimal(total)
        )

        variance = (
            Decimal(2 * positive * negative)
            * Decimal(2 * positive * negative - total)
        ) / (
            Decimal(total ** 2)
            * Decimal(total - 1)
        )

        if variance <= 0:
            return None

        standard_deviation = variance.sqrt()

        z_score = (
            Decimal(runs) - expected
        ) / standard_deviation

        return z_score

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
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

                if previous <= 0:
                    valid = False
                    break

                returns.append(
                    (current - previous) / previous
                )

            if not valid or len(returns) != period:
                continue

            z_score = self._calculate_z_score(returns)

            if z_score is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=z_score,
                )
            )

        return results
          
