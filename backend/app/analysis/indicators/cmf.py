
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
class CMFConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        super().__post_init__()


class CMFIndicator(TechnicalIndicator):
    """
    Chaikin Money Flow indicator.

    Measures buying and selling pressure using price
    location within the candle range and trading volume.

    Money Flow Multiplier:
        ((Close - Low) - (High - Close)) / (High - Low)

    CMF:
        Sum(Money Flow Volume) / Sum(Volume)

    Output:
        cmf
    """

    def __init__(self, period: int = 20) -> None:
        self.config = CMFConfig(period=period)

    @property
    def name(self) -> str:
        return f"cmf_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period:
            raise ValueError(
                f"CMF requires at least {period} candles"
            )

        money_flow_volumes: list[Decimal] = []
        volumes: list[Decimal] = []

        for index, candle in enumerate(candles):
            if candle.volume < 0:
                raise ValueError(
                    f"Negative volume at candle index {index}"
                )

            candle_range = candle.high - candle.low

            if candle_range == 0:
                multiplier = Decimal("0")
            else:
                multiplier = (
                    (candle.close - candle.low)
                    - (candle.high - candle.close)
                ) / candle_range

            money_flow_volume = multiplier * candle.volume

            money_flow_volumes.append(money_flow_volume)
            volumes.append(candle.volume)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
        )

        for index in range(period - 1, len(candles)):
            start_index = index - period + 1

            window_money_flow = sum(
                money_flow_volumes[start_index:index + 1],
                Decimal("0"),
            )

            window_volume = sum(
                volumes[start_index:index + 1],
                Decimal("0"),
            )

            if window_volume == 0:
                cmf_value = Decimal("0")
            else:
                cmf_value = window_money_flow / window_volume

            results.append(
                IndicatorValue(
                    name="cmf",
                    value=cmf_value,
                    timestamp=candles[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
