
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class CMOConfig:
    period: int = 14

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class CMOIndicator(TechnicalIndicator):
    """
    Calculates Chande Momentum Oscillator (CMO).

    Formula:
        CMO = 100 * (Sum Gains - Sum Losses)
                    / (Sum Gains + Sum Losses)

    Range:
        -100 to +100

    Output:
        cmo
    """

    def __init__(self, period: int = 14) -> None:
        self.config = CMOConfig(period=period)

    @property
    def name(self) -> str:
        return f"cmo_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(data, period + 1)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "chande_momentum_oscillator"),
        )

        for index in range(period, len(data)):
            start = index - period + 1

            gains = Decimal("0")
            losses = Decimal("0")

            for position in range(start, index + 1):
                change = (
                    data[position].close
                    - data[position - 1].close
                )

                if change > 0:
                    gains += change
                elif change < 0:
                    losses += abs(change)

            denominator = gains + losses

            if denominator == 0:
                cmo = Decimal("0")
            else:
                cmo = (
                    (gains - losses)
                    / denominator
                    * Decimal("100")
                )

            results.append(
                IndicatorValue(
                    name="cmo",
                    value=cmo,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
