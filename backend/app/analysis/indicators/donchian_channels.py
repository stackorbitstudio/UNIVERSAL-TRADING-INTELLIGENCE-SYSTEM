
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class DonchianChannelsConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        super().__post_init__()


class DonchianChannelsIndicator(TechnicalIndicator):
    """
    Donchian Channels indicator.

    Upper Band:
        Highest high over the selected period.

    Lower Band:
        Lowest low over the selected period.

    Middle Band:
        Average of upper and lower bands.

    Outputs:
        donchian_upper
        donchian_middle
        donchian_lower
    """

    def __init__(self, period: int = 20) -> None:
        self.config = DonchianChannelsConfig(period=period)

    @property
    def name(self) -> str:
        return f"donchian_channels_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period:
            raise ValueError(
                f"Donchian Channels requires at least {period} candles"
            )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
        )

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            upper_band = max(
                candle.high for candle in window
            )

            lower_band = min(
                candle.low for candle in window
            )

            middle_band = (
                upper_band + lower_band
            ) / Decimal("2")

            timestamp = candles[index].timestamp

            results.extend([
                IndicatorValue(
                    name="donchian_upper",
                    value=upper_band,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="donchian_middle",
                    value=middle_band,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="donchian_lower",
                    value=lower_band,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
            ])

        return results
  
