
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class PivotPointsConfig:
    method: str = "classic"

    def __post_init__(self) -> None:
        allowed_methods = {"classic"}

        if self.method not in allowed_methods:
            raise ValueError(
                f"Unsupported pivot method: {self.method}"
            )


class PivotPointsIndicator(TechnicalIndicator):
    """
    Classic Pivot Points indicator.

    Calculates support and resistance levels from
    the previous candle's high, low, and close.

    Outputs:
    - pivot
    - resistance_1, resistance_2, resistance_3
    - support_1, support_2, support_3
    """

    def __init__(self, method: str = "classic") -> None:
        self.config = PivotPointsConfig(method=method)

    @property
    def name(self) -> str:
        return f"pivot_points_{self.config.method}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, 2)

        results: list[IndicatorValue] = []

        parameters = (
            ("method", self.config.method),
            ("source", "previous_candle"),
        )

        for index in range(1, len(data)):
            previous = data[index - 1]
            current = data[index]

            high = previous.high
            low = previous.low
            close = previous.close

            pivot = (high + low + close) / Decimal("3")

            resistance_1 = (Decimal("2") * pivot) - low
            support_1 = (Decimal("2") * pivot) - high

            resistance_2 = pivot + (high - low)
            support_2 = pivot - (high - low)

            resistance_3 = high + (
                Decimal("2") * (pivot - low)
            )

            support_3 = low - (
                Decimal("2") * (high - pivot)
            )

            values = (
                ("pivot", pivot),
                ("resistance_1", resistance_1),
                ("resistance_2", resistance_2),
                ("resistance_3", resistance_3),
                ("support_1", support_1),
                ("support_2", support_2),
                ("support_3", support_3),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=f"pivot_{name}",
                        value=value,
                        timestamp=current.timestamp,
                        parameters=parameters,
                    )
                )

        return results
                                        
