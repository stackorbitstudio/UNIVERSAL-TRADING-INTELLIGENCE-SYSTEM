
from abc import ABC, abstractmethod
from typing import Sequence

from .models import StrategyConfig, StrategySignal


class BaseStrategy(ABC):
    strategy_id: str

    @abstractmethod
    def evaluate(
        self,
        candles: Sequence[dict],
        symbol: str,
        market: str,
        timeframe: str,
        config: StrategyConfig | None = None,
    ) -> StrategySignal:
        raise NotImplementedError


    @staticmethod
    def _signal(
        strategy_id,
        symbol,
        market,
        timeframe,
        direction,
        reason,
        confidence="0",
        entry=None,
        stop_loss=None,
        take_profit=None,
        metadata=None,
    ):
        from decimal import Decimal

        return StrategySignal(
            strategy_id=strategy_id,
            symbol=symbol,
            market=market,
            timeframe=timeframe,
            direction=direction,
            reason=reason,
            confidence=Decimal(str(confidence)),
            entry=None if entry is None else Decimal(str(entry)),
            stop_loss=None if stop_loss is None else Decimal(str(stop_loss)),
            take_profit=None if take_profit is None else Decimal(str(take_profit)),
            metadata=metadata or {},
        )


def candle_values(candles):
    return [
        float(candle["close"])
        for candle in candles
        if candle.get("close") is not None
    ]


def average(values):
    return sum(values) / len(values) if values else 0.0
      
