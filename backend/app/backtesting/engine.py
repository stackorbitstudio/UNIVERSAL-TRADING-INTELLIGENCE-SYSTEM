
"""Historical backtesting engine for UTIS.

Evaluates a strategy on closed historical candles, simulates entry on the
next candle open, manages stop-loss/take-profit exits, and calculates
risk-based position sizes and execution costs.

This module is for research and signal evaluation only.
It never submits live orders.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Callable
from uuid import uuid4

from app.analysis.models import AnalysisInput
from app.backtesting.costs import calculate_execution_cost
from app.backtesting.execution import simulate_entry, simulate_exit
from app.backtesting.models import (
    BacktestMetrics,
    BacktestRequest,
    BacktestResult,
    ExecutionCost,
    SimulatedTrade,
)
from app.strategies.trend_pullback import evaluate as evaluate_trend_pullback


ZERO = Decimal("0")
ONE_HUNDRED = Decimal("100")


class BacktestEngine:
    """Run historical strategy simulations without executing live trades."""

    def __init__(
        self,
        strategy: Callable[[AnalysisInput], object] | None = None,
    ) -> None:
        """Initialize the engine.

        A custom strategy may be supplied as a callable accepting an
        AnalysisInput and returning a signal with direction, stop_loss,
        and take_profit attributes.

        When omitted, the existing UTIS trend-pullback strategy is used.
        """

        self.strategy = strategy or evaluate_trend_pullback

    def run(self, request: BacktestRequest) -> BacktestResult:
        """Execute one historical backtest and return its results."""

        started_at = datetime.now(timezone.utc)
        data = request.data
        config = request.config
        candles = data.candles

        final_index = (
            request.end_index
            if request.end_index is not None
            else len(candles) - 1
        )

        trades: list[SimulatedTrade] = []
        warnings: list[str] = []

        equity = config.initial_capital
        peak_equity = equity
        maximum_drawdown = ZERO
        maximum_drawdown_percent = ZERO

        # A signal is evaluated only after a candle has closed.
        # Its simulated entry is placed at the following candle's open.
        for signal_index in range(
            request.start_index,
            final_index,
        ):
            history = AnalysisInput(
                instrument_id=data.instrument_id,
                symbol=data.symbol,
                market=data.market,
                timeframe=data.timeframe,
                candles=tuple(candles[: signal_index + 1]),
            )

            signal = self.strategy(history)
            direction = getattr(signal, "direction", None)

            if direction not in ("BUY", "SELL"):
                continue

            stop_loss = getattr(signal, "stop_loss", None)
            take_profit = getattr(signal, "take_profit", None)

            if stop_loss is None or take_profit is None:
                warnings.append(
                    f"Signal at index {signal_index} had no valid "
                    "stop-loss or take-profit; it was skipped."
                )
                continue

            entry_index = signal_index + 1
            entry_candle = candles[entry_index]

            entry_fill = simulate_entry(
                entry_candle,
                direction,
                use_next_open=True,
            )

            entry_price = entry_fill.price

            if direction == "BUY":
                valid_levels = (
                    stop_loss < entry_price < take_profit
                )
            else:
                valid_levels = (
                    take_profit < entry_price < stop_loss
                )

            if not valid_levels:
                warnings.append(
                    f"Signal at index {signal_index} had invalid "
                    "stop-loss/take-profit levels relative to the "
                    "simulated entry price; it was skipped."
                )
                continue

            price_risk = abs(entry_price - stop_loss)

            if price_risk <= ZERO:
                continue

            risk_budget = (
                equity
                * config.risk_per_trade_percent
                / ONE_HUNDRED
            )

            quantity = risk_budget / price_risk

            if quantity <= ZERO:
                continue

            exit_simulation = simulate_exit(
                candles[entry_index: final_index + 1],
                direction=direction,
                stop_loss=stop_loss,
                take_profit=take_profit,
                start_index=0,
            )

            exit_fill = exit_simulation.exit_fill
            exit_price = exit_fill.price

            if direction == "BUY":
                gross_pnl = (exit_price - entry_price) * quantity
            else:
                gross_pnl = (entry_price - exit_price) * quantity

            entry_cost = calculate_execution_cost(
                entry_price,
                quantity,
                config,
            )
            exit_cost = calculate_execution_cost(
                exit_price,
                quantity,
                config,
            )

            combined_cost = ExecutionCost(
                spread=entry_cost.spread + exit_cost.spread,
                slippage=entry_cost.slippage + exit_cost.slippage,
                commission=(
                    entry_cost.commission + exit_cost.commission
                ),
            )

            net_pnl = gross_pnl - combined_cost.total
            risk_amount = price_risk * quantity
            r_multiple = (
                net_pnl / risk_amount
                if risk_amount > ZERO
                else None
            )

            trade = SimulatedTrade(
                trade_id=str(uuid4()),
                symbol=data.symbol,
                market=data.market,
                timeframe=data.timeframe,
                direction=direction,
                entry_time=entry_fill.timestamp,
                entry_price=entry_price,
                quantity=quantity,
                stop_loss=stop_loss,
                take_profit=take_profit,
                status="CLOSED",
                exit_time=exit_fill.timestamp,
                exit_price=exit_price,
                exit_reason=exit_simulation.exit_reason,
                gross_pnl=gross_pnl,
                execution_cost=combined_cost,
                net_pnl=net_pnl,
                risk_amount=risk_amount,
                r_multiple=r_multiple,
            )

            trades.append(trade)

            equity += net_pnl
            equity = max(equity, ZERO)

            if equity > peak_equity:
                peak_equity = equity

            current_drawdown = peak_equity - equity

            if current_drawdown > maximum_drawdown:
                maximum_drawdown = current_drawdown

                if peak_equity > ZERO:
                    maximum_drawdown_percent = (
                        current_drawdown
                        / peak_equity
                        * ONE_HUNDRED
                    )

            # The current engine supports one open position at a time.
            # The next signal is evaluated only after this simulated
            # position has completed its historical exit.

        metrics = self._calculate_metrics(
            trades=trades,
            maximum_drawdown=maximum_drawdown,
            maximum_drawdown_percent=maximum_drawdown_percent,
        )

        completed_at = datetime.now(timezone.utc)

        return BacktestResult(
            run_id=str(uuid4()),
            strategy_id=request.strategy_id,
            symbol=data.symbol,
            market=data.market,
            timeframe=data.timeframe,
            started_at=started_at,
            completed_at=completed_at,
            initial_capital=config.initial_capital,
            final_equity=equity,
            trades=tuple(trades),
            metrics=metrics,
            warnings=tuple(warnings),
        )

    @staticmethod
    def _calculate_metrics(
        trades: list[SimulatedTrade],
        maximum_drawdown: Decimal,
        maximum_drawdown_percent: Decimal,
    ) -> BacktestMetrics:
        """Calculate basic realized-trade performance statistics."""

        total_trades = len(trades)

        winning_trades = sum(
            1 for trade in trades if trade.net_pnl > ZERO
        )
        losing_trades = sum(
            1 for trade in trades if trade.net_pnl < ZERO
        )
        breakeven_trades = (
            total_trades - winning_trades - losing_trades
        )

        gross_profit = sum(
            (trade.net_pnl for trade in trades if trade.net_pnl > ZERO),
            ZERO,
        )

        gross_loss = abs(
            sum(
                (
                    trade.net_pnl
                    for trade in trades
                    if trade.net_pnl < ZERO
                ),
                ZERO,
            )
        )

        total_costs = sum(
            (trade.execution_cost.total for trade in trades),
            ZERO,
        )

        net_profit = sum(
            (trade.net_pnl for trade in trades),
            ZERO,
        )

        win_rate = (
            Decimal(winning_trades)
            / Decimal(total_trades)
            * ONE_HUNDRED
            if total_trades
            else ZERO
        )

        profit_factor = (
            gross_profit / gross_loss
            if gross_loss > ZERO
            else None
        )

        r_values = [
            trade.r_multiple
            for trade in trades
            if trade.r_multiple is not None
        ]

        total_r = sum(r_values, ZERO)

        expectancy_r = (
            total_r / Decimal(len(r_values))
            if r_values
            else ZERO
        )

        return BacktestMetrics(
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            breakeven_trades=breakeven_trades,
            gross_profit=gross_profit,
            gross_loss=gross_loss,
            total_costs=total_costs,
            net_profit=net_profit,
            win_rate_percent=win_rate,
            profit_factor=profit_factor,
            expectancy_r=expectancy_r,
            total_r=total_r,
            maximum_drawdown=maximum_drawdown,
            maximum_drawdown_percent=maximum_drawdown_percent,
)
      
