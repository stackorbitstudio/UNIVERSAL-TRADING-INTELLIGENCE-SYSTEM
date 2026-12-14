"""Trend pullback strategy. Uses only candles up to the latest closed one."""

from dataclasses import dataclass
from decimal import Decimal

from app.analysis.indicators.ema import EMAIndicator
from app.analysis.indicators.rsi import RSIIndicator
from app.analysis.models import AnalysisInput


@dataclass(frozen=True)
class Signal:
    symbol: str
    direction: str  # BUY, SELL, WAIT, NO_TRADE
    reason: str
    entry: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None


@dataclass(frozen=True)
class TrendPullbackConfig:
    fast: int = 20
    slow: int = 50
    rsi_period: int = 14
    swing: int = 10
    reward_ratio: Decimal = Decimal("2")


def evaluate(data: AnalysisInput, config: TrendPullbackConfig = TrendPullbackConfig()) -> Signal:
    candles = data.candles
    if len(candles) < config.slow + 2:
        return Signal(data.symbol, "NO_TRADE", "not enough candles")

    fast = EMAIndicator(config.fast).calculate(data)[-1].value
    slow = EMAIndicator(config.slow).calculate(data)[-1].value
    rsi = RSIIndicator(config.rsi_period).calculate(data)[-1].value
    last, previous = candles[-1], candles[-2]
    recent = candles[-config.swing:]

    if fast > slow and last.close > slow:
        pulled_back = min(c.low for c in recent) <= fast
        if pulled_back and last.close > previous.high and rsi < 70:
            stop = min(c.low for c in recent)
            risk = last.close - stop
            if risk > 0:
                return Signal(data.symbol, "BUY", "uptrend pullback confirmed",
                              last.close, stop, last.close + risk * config.reward_ratio)
        return Signal(data.symbol, "WAIT", "uptrend, waiting for confirmation")

    if fast < slow and last.close < slow:
        pulled_back = max(c.high for c in recent) >= fast
        if pulled_back and last.close < previous.low and rsi > 30:
            stop = max(c.high for c in recent)
            risk = stop - last.close
            target = last.close - risk * config.reward_ratio
            if risk > 0 and target > 0:
                return Signal(data.symbol, "SELL", "downtrend pullback confirmed",
                              last.close, stop, target)
        return Signal(data.symbol, "WAIT", "downtrend, waiting for confirmation")

    return Signal(data.symbol, "NO_TRADE", "no clear trend")
