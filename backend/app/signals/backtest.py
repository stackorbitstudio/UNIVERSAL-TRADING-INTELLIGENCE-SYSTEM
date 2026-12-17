
"""Signal backtesting integration for UTIS Phase 6.

Connects the signal strategy interface to the shared historical
backtesting engine. This module performs simulations only and
never executes live trades.
"""

from dataclasses import dataclass
from decimal import Decimal

from app.analysis.models import AnalysisInput
from app.backtesting.engine import BacktestEngine
from app.backtesting.models import (
    BacktestConfig,
    BacktestRequest,
    BacktestResult,
)
from app.strategies.trend_pullback import (
    TrendPullbackConfig,
    evaluate,
)


ZERO = Decimal("0")
ONE_HUNDRED = Decimal("100")


@dataclass(frozen=True)
class BacktestReport:
    """Backward-compatible summary of a signal strategy backtest."""

    trades: int
    wins: int
    total_r: Decimal
    max_drawdown_r: Decimal

    @property
    def losses(self) -> int:
        """Return the number of losing trades."""

        return max(self.trades - self.wins, 0)

    @property
    def win_rate_percent(self) -> Decimal:
        """Return the percentage of winning trades."""

        if self.trades == 0:
            return ZERO

        return Decimal(self.wins) / Decimal(self.trades) * ONE_HUNDRED

    @property
    def expectancy_r(self) -> Decimal:
        """Return average R per completed trade."""

        if self.trades == 0:
            return ZERO

        return self.total_r / Decimal(self.trades)


def _validate_inputs(
    data: AnalysisInput,
    config: TrendPullbackConfig,
    cost_percent: Decimal,
    window: int,
) -> None:
    """Validate the compatibility wrapper inputs."""

    if not isinstance(data, AnalysisInput):
        raise TypeError("data must be an AnalysisInput instance.")

    if not isinstance(config, TrendPullbackConfig):
        raise TypeError(
            "config must be a TrendPullbackConfig instance."
        )

    if not isinstance(cost_percent, Decimal):
        raise TypeError("cost_percent must be a Decimal.")

    if cost_percent < ZERO:
        raise ValueError("cost_percent cannot be negative.")

    if window < 1:
        raise ValueError("window must be at least 1.")

    if len(data.candles) < 3:
        raise ValueError(
            "At least three candles are required for backtesting."
        )


def run_detailed_backtest(
    data: AnalysisInput,
    strategy_id: str = "trend_pullback",
    config: TrendPullbackConfig = TrendPullbackConfig(),
    backtest_config: BacktestConfig | None = None,
    window: int = 300,
) -> BacktestResult:
    """Run a detailed backtest through the shared UTIS engine.

    The strategy is evaluated only on candles available at that point.
    Simulated entries occur at the following candle open.
    """

    if not isinstance(data, AnalysisInput):
        raise TypeError("data must be an AnalysisInput instance.")

    if not isinstance(config, TrendPullbackConfig):
        raise TypeError(
            "config must be a TrendPullbackConfig instance."
        )

    if not strategy_id.strip():
        raise ValueError("strategy_id cannot be empty.")

    if window < 1:
        raise ValueError("window must be at least 1.")

    if len(data.candles) < 3:
        raise ValueError(
            "At least three candles are required for backtesting."
        )

    selected_config = backtest_config or BacktestConfig()

    if not isinstance(selected_config, BacktestConfig):
        raise TypeError(
            "backtest_config must be a BacktestConfig instance."
        )

    def strategy(history: AnalysisInput):
        """Evaluate the strategy using a bounded candle history."""

        candles = history.candles[-window:]

        bounded_history = AnalysisInput(
            instrument_id=history.instrument_id,
            symbol=history.symbol,
            market=history.market,
            timeframe=history.timeframe,
            candles=candles,
        )

        return evaluate(bounded_history, config)

    engine = BacktestEngine(strategy=strategy)

    request = BacktestRequest(
        data=data,
        config=selected_config,
        start_index=0,
        end_index=None,
        strategy_id=strategy_id,
    )

    return engine.run(request)


def run_backtest(
    data: AnalysisInput,
    config: TrendPullbackConfig = TrendPullbackConfig(),
    cost_percent: Decimal = Decimal("0.1"),
    window: int = 300,
) -> BacktestReport:
    """Run a backtest and return the legacy compact report.

    cost_percent is treated as commission percentage per simulated
    execution. Spread and slippage remain zero unless a detailed
    BacktestConfig is supplied through run_detailed_backtest().
    """

    _validate_inputs(
        data=data,
        config=config,
        cost_percent=cost_percent,
        window=window,
    )

    backtest_config = BacktestConfig(
        commission_percent=cost_percent,
    )

    result = run_detailed_backtest(
        data=data,
        strategy_id="trend_pullback",
        config=config,
        backtest_config=backtest_config,
        window=window,
    )

    equity_r = ZERO
    peak_r = ZERO
    maximum_drawdown_r = ZERO

    for trade in result.trades:
        if trade.r_multiple is None:
            continue

        equity_r += trade.r_multiple
        peak_r = max(peak_r, equity_r)

        current_drawdown = peak_r - equity_r
        maximum_drawdown_r = max(
            maximum_drawdown_r,
            current_drawdown,
        )

    return BacktestReport(
        trades=result.metrics.total_trades,
        wins=result.metrics.winning_trades,
        total_r=result.metrics.total_r,
        max_drawdown_r=maximum_drawdown_r,
        )
        
