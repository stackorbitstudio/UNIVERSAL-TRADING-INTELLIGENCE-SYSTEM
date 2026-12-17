
"""Performance metrics for UTIS historical backtesting.

Calculates trade outcomes, profitability, win rate, profit factor,
R-multiples, expectancy, and drawdown statistics.

All financial calculations use Decimal.

These metrics describe historical simulation results only.
They do not predict or guarantee future performance.
"""

from decimal import Decimal
from typing import Iterable

from app.backtesting.models import BacktestMetrics, SimulatedTrade


ZERO = Decimal("0")
ONE_HUNDRED = Decimal("100")


def _validate_drawdown(value: Decimal, name: str) -> None:
    """Ensure a drawdown value is non-negative."""

    if value < ZERO:
        raise ValueError(f"{name} cannot be negative.")


def calculate_total_pnl(
    trades: Iterable[SimulatedTrade],
) -> Decimal:
    """Return the sum of realized net profit and loss."""

    return sum(
        (trade.net_pnl for trade in trades),
        ZERO,
    )


def calculate_total_costs(
    trades: Iterable[SimulatedTrade],
) -> Decimal:
    """Return the total spread, slippage, and commission costs."""

    return sum(
        (trade.execution_cost.total for trade in trades),
        ZERO,
    )


def calculate_win_rate(
    trades: Iterable[SimulatedTrade],
) -> Decimal:
    """Calculate winning trades as a percentage of closed trades.

    A trade is considered a winner only when its net P&L is positive.
    Breakeven trades are not counted as wins.
    """

    closed_trades = [
        trade for trade in trades
        if trade.status == "CLOSED"
    ]

    if not closed_trades:
        return ZERO

    winners = sum(
        1 for trade in closed_trades
        if trade.net_pnl > ZERO
    )

    return (
        Decimal(winners)
        / Decimal(len(closed_trades))
        * ONE_HUNDRED
    )


def calculate_profit_factor(
    trades: Iterable[SimulatedTrade],
) -> Decimal | None:
    """Calculate gross winning net P&L divided by losing net P&L.

    Returns None when there are no losing trades, because the ratio
    cannot be meaningfully calculated with a zero denominator.
    """

    closed_trades = [
        trade for trade in trades
        if trade.status == "CLOSED"
    ]

    winning_profit = sum(
        (
            trade.net_pnl
            for trade in closed_trades
            if trade.net_pnl > ZERO
        ),
        ZERO,
    )

    losing_amount = abs(
        sum(
            (
                trade.net_pnl
                for trade in closed_trades
                if trade.net_pnl < ZERO
            ),
            ZERO,
        )
    )

    if losing_amount == ZERO:
        return None

    return winning_profit / losing_amount


def calculate_expectancy_r(
    trades: Iterable[SimulatedTrade],
) -> Decimal:
    """Calculate average R-multiple across trades with valid R values."""

    r_values = [
        trade.r_multiple
        for trade in trades
        if (
            trade.status == "CLOSED"
            and trade.r_multiple is not None
        )
    ]

    if not r_values:
        return ZERO

    return sum(r_values, ZERO) / Decimal(len(r_values))


def calculate_total_r(
    trades: Iterable[SimulatedTrade],
) -> Decimal:
    """Calculate the sum of realized trade R-multiples."""

    return sum(
        (
            trade.r_multiple
            for trade in trades
            if (
                trade.status == "CLOSED"
                and trade.r_multiple is not None
            )
        ),
        ZERO,
    )


def calculate_drawdown_metrics(
    maximum_drawdown: Decimal = ZERO,
    maximum_drawdown_percent: Decimal = ZERO,
) -> tuple[Decimal, Decimal]:
    """Validate and return supplied drawdown values.

    Drawdown calculation from an equity curve is handled separately
    by the UTIS equity module.
    """

    _validate_drawdown(maximum_drawdown, "Maximum drawdown")
    _validate_drawdown(
        maximum_drawdown_percent,
        "Maximum drawdown percentage",
    )

    return maximum_drawdown, maximum_drawdown_percent


def calculate_metrics(
    trades: Iterable[SimulatedTrade],
    *,
    maximum_drawdown: Decimal = ZERO,
    maximum_drawdown_percent: Decimal = ZERO,
) -> BacktestMetrics:
    """Build a complete BacktestMetrics object from simulated trades.

    Only CLOSED trades are included in performance statistics.
    Trade costs are included in net P&L and outcome classification.

    gross_profit and gross_loss represent positive and negative
    realized gross P&L before execution costs.
    net_profit represents realized P&L after execution costs.
    Profit factor uses net trade outcomes after execution costs.
    """

    closed_trades = [
        trade for trade in trades
        if trade.status == "CLOSED"
    ]

    maximum_drawdown, maximum_drawdown_percent = (
        calculate_drawdown_metrics(
            maximum_drawdown,
            maximum_drawdown_percent,
        )
    )

    total_trades = len(closed_trades)

    winning_trades = sum(
        1 for trade in closed_trades
        if trade.net_pnl > ZERO
    )

    losing_trades = sum(
        1 for trade in closed_trades
        if trade.net_pnl < ZERO
    )

    breakeven_trades = (
        total_trades
        - winning_trades
        - losing_trades
    )

    gross_profit = sum(
        (
            trade.gross_pnl
            for trade in closed_trades
            if trade.gross_pnl > ZERO
        ),
        ZERO,
    )

    gross_loss = abs(
        sum(
            (
                trade.gross_pnl
                for trade in closed_trades
                if trade.gross_pnl < ZERO
            ),
            ZERO,
        )
    )

    total_costs = calculate_total_costs(closed_trades)
    net_profit = calculate_total_pnl(closed_trades)

    win_rate = calculate_win_rate(closed_trades)
    profit_factor = calculate_profit_factor(closed_trades)
    expectancy_r = calculate_expectancy_r(closed_trades)
    total_r = calculate_total_r(closed_trades)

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
