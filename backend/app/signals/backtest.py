"""Simple single-position backtest.

Signal on a closed candle, entry at the next open. If a candle touches both
stop and target, the stop is assumed to be hit first.
"""

from dataclasses import dataclass
from decimal import Decimal

from app.analysis.models import AnalysisInput
from app.strategies.trend_pullback import TrendPullbackConfig, evaluate


@dataclass(frozen=True)
class BacktestReport:
    trades: int
    wins: int
    total_r: Decimal
    max_drawdown_r: Decimal

    @property
    def expectancy_r(self) -> Decimal:
        return self.total_r / self.trades if self.trades else Decimal("0")


def run_backtest(data: AnalysisInput, config: TrendPullbackConfig = TrendPullbackConfig(),
                 cost_percent: Decimal = Decimal("0.1"), window: int = 300) -> BacktestReport:
    candles = data.candles
    results: list[Decimal] = []
    i = config.slow + 2

    while i < len(candles) - 1:
        history = AnalysisInput(data.instrument_id, data.symbol, data.market,
                                data.timeframe, candles[max(0, i + 1 - window):i + 1])
        signal = evaluate(history, config)
        if signal.direction not in ("BUY", "SELL"):
            i += 1
            continue

        side = Decimal("1") if signal.direction == "BUY" else Decimal("-1")
        entry = candles[i + 1].open
        stop = signal.stop_loss
        risk = (entry - stop) * side
        if risk <= 0:  # price gapped past the stop
            i += 1
            continue
        target = entry + side * risk * config.reward_ratio

        exit_price, j = candles[-1].close, len(candles) - 1
        for k in range(i + 1, len(candles)):
            c = candles[k]
            stopped = c.low <= stop if side > 0 else c.high >= stop
            reached = c.high >= target if side > 0 else c.low <= target
            if stopped:
                gapped = c.open < stop if side > 0 else c.open > stop
                exit_price, j = (c.open if gapped else stop), k
                break
            if reached:
                exit_price, j = target, k
                break

        cost = entry * cost_percent / 100
        results.append(((exit_price - entry) * side - cost) / risk)
        i = j + 1

    equity = peak = drawdown = Decimal("0")
    for r in results:
        equity += r
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)

    return BacktestReport(len(results), sum(r > 0 for r in results), equity, drawdown)
