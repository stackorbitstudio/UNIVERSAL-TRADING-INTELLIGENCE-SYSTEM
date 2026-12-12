
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class FibonacciConfig:
    period: int = 50

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Fibonacci period must be at least 2.")


class FibonacciRetracementIndicator(TechnicalIndicator):
    """
    Rolling Fibonacci retracement levels.

    Uses the highest high and lowest low of the
    configured lookback window.

    Outputs:
    - fib_0
    - fib_236
    - fib_382
    - fib_500
    - fib_618
    - fib_786
    - fib_1000
    """

    LEVELS = (
        ("fib_0", Decimal("0")),
        ("fib_236", Decimal("0.236")),
        ("fib_382", Decimal("0.382")),
        ("fib_500", Decimal("0.500")),
        ("fib_618", Decimal("0.618")),
        ("fib_786", Decimal("0.786")),
        ("fib_1000", Decimal("1.000")),
    )

    def __init__(self, period: int = 50) -> None:
        self.config = FibonacciConfig(period=period)

    @property
    def name(self) -> str:
        return f"fibonacci_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("method", "rolling_high_low"),
        )

        for index in range(self.config.period - 1, len(data)):
            window_start = index - self.config.period + 1
            window = data[window_start:index + 1]

            highest_high = max(
                candle.high for candle in window
            )
            lowest_low = min(
                candle.low for candle in window
            )

            price_range = highest_high - lowest_low

            current_close = data[index].close

            # Determine whether the latest swing movement
            # is upward or downward.
            highest_index = max(
                range(window_start, index + 1),
                key=lambda i: data[i].high,
            )

            lowest_index = min(
                range(window_start, index + 1),
                key=lambda i: data[i].low,
            )

            upward_swing = lowest_index < highest_index

            for level_name, ratio in self.LEVELS:
                if upward_swing:
                    value = highest_high - (
                        price_range * ratio
                    )
                else:
                    value = lowest_low + (
                        price_range * ratio
                    )

                results.append(
                    IndicatorValue(
                        name=level_name,
                        value=value,
                        timestamp=data[index].timestamp,
                        parameters=parameters,
                    )
                )

        return results
  
