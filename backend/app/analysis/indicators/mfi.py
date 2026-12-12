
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
class MFIConfig(IndicatorConfig):
    period: int = 14

    def __post_init__(self) -> None:
        super().__post_init__()


class MFIIndicator(TechnicalIndicator):
    """
    Money Flow Index.

    Uses typical price and volume to measure buying
    and selling pressure.

    Typical Price:
        (High + Low + Close) / 3

    Raw Money Flow:
        Typical Price * Volume

    MFI:
        100 - (100 / (1 + Money Flow Ratio))

    Output:
        mfi

    Values range from 0 to 100.
    """

    def __init__(self, period: int = 14) -> None:
        self.config = MFIConfig(period=period)

    @property
    def name(self) -> str:
        return f"mfi_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period + 1:
            raise ValueError(
                f"MFI requires at least {period + 1} candles"
            )

        typical_prices: list[Decimal] = []
        raw_money_flows: list[Decimal] = []

        for index, candle in enumerate(candles):
            if candle.volume < 0:
                raise ValueError(
                    f"Negative volume at candle index {index}"
                )

            typical_price = (
                candle.high + candle.low + candle.close
            ) / Decimal("3")

            typical_prices.append(typical_price)
            raw_money_flows.append(
                typical_price * candle.volume
            )

        positive_flows: list[Decimal] = []
        negative_flows: list[Decimal] = []

        for index in range(1, len(candles)):
            current_price = typical_prices[index]
            previous_price = typical_prices[index - 1]
            money_flow = raw_money_flows[index]

            if current_price > previous_price:
                positive_flows.append(money_flow)
                negative_flows.append(Decimal("0"))

            elif current_price < previous_price:
                positive_flows.append(Decimal("0"))
                negative_flows.append(money_flow)

            else:
                positive_flows.append(Decimal("0"))
                negative_flows.append(Decimal("0"))

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
        )

        for index in range(period - 1, len(positive_flows)):
            start_index = index - period + 1

            positive_money_flow = sum(
                positive_flows[start_index:index + 1],
                Decimal("0"),
            )

            negative_money_flow = sum(
                negative_flows[start_index:index + 1],
                Decimal("0"),
            )

            if (
                positive_money_flow == 0
                and negative_money_flow == 0
            ):
                mfi_value = Decimal("50")

            elif negative_money_flow == 0:
                mfi_value = Decimal("100")

            elif positive_money_flow == 0:
                mfi_value = Decimal("0")

            else:
                money_flow_ratio = (
                    positive_money_flow / negative_money_flow
                )

                mfi_value = (
                    Decimal("100")
                    - (
                        Decimal("100")
                        / (Decimal("1") + money_flow_ratio)
                    )
                )

            candle_index = index + 1

            results.append(
                IndicatorValue(
                    name="mfi",
                    value=mfi_value,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        return results
      
