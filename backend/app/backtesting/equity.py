
"""Equity curve and drawdown calculations for UTIS backtesting.

Builds a realized equity curve from the initial capital and closed
simulated trades.

All financial calculations use Decimal.

This module is for historical analysis only. It does not manage
live account balances or execute trades.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterable

from app.backtesting.models import SimulatedTrade


ZERO = Decimal("0")
ONE_HUNDRED = Decimal("100")


@dataclass(frozen=True)
class EquityPoint:
    """One point in a historical backtest equity curve."""

    timestamp: datetime
    balance: Decimal
    peak_equity: Decimal
    drawdown: Decimal
    drawdown_percent: Decimal
    trade_id: str | None = None

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("Equity timestamp must be timezone-aware.")

        if self.balance < ZERO:
            raise ValueError("Equity balance cannot be negative.")

        if self.peak_equity < ZERO:
            raise ValueError("Peak equity cannot be negative.")

        if self.drawdown < ZERO:
            raise ValueError("Drawdown cannot be negative.")

        if self.drawdown_percent < ZERO:
            raise ValueError("Drawdown percentage cannot be negative.")


@dataclass(frozen=True)
class EquityCurve:
    """Complete realized equity curve for one backtest."""

    initial_capital: Decimal
    final_equity: Decimal
    points: tuple[EquityPoint, ...]
    maximum_drawdown: Decimal
    maximum_drawdown_percent: Decimal

    def __post_init__(self) -> None:
        if self.initial_capital <= ZERO:
            raise ValueError("Initial capital must be positive.")

        if self.final_equity < ZERO:
            raise ValueError("Final equity cannot be negative.")

        if self.maximum_drawdown < ZERO:
            raise ValueError("Maximum drawdown cannot be negative.")

        if self.maximum_drawdown_percent < ZERO:
            raise ValueError(
                "Maximum drawdown percentage cannot be negative."
            )


def _closed_trades_in_order(
    trades: Iterable[SimulatedTrade],
) -> list[SimulatedTrade]:
    """Return closed trades ordered by exit time."""

    closed = [
        trade
        for trade in trades
        if trade.status == "CLOSED"
    ]

    for trade in closed:
        if trade.exit_time is None:
            raise ValueError(
                f"Closed trade {trade.trade_id} has no exit timestamp."
            )

    return sorted(
        closed,
        key=lambda trade: trade.exit_time,
    )


def calculate_equity_curve(
    initial_capital: Decimal,
    trades: Iterable[SimulatedTrade],
) -> EquityCurve:
    """Build a realized equity curve from closed simulated trades.

    The initial capital is represented by the starting balance.
    Each subsequent point is recorded after a trade closes.

    Net P&L is used, so spread, slippage, and commission costs
    already included in each trade are reflected in the balance.
    """

    if initial_capital <= ZERO:
        raise ValueError("Initial capital must be positive.")

    ordered_trades = _closed_trades_in_order(trades)

    balance = initial_capital
    peak_equity = initial_capital

    maximum_drawdown = ZERO
    maximum_drawdown_percent = ZERO

    points: list[EquityPoint] = []

    if ordered_trades:
        first_timestamp = ordered_trades[0].entry_time
    else:
        from datetime import datetime, timezone

        first_timestamp = datetime.now(timezone.utc)

    points.append(
        EquityPoint(
            timestamp=first_timestamp,
            balance=balance,
            peak_equity=peak_equity,
            drawdown=ZERO,
            drawdown_percent=ZERO,
            trade_id=None,
        )
    )

    for trade in ordered_trades:
        balance = max(balance + trade.net_pnl, ZERO)

        if balance > peak_equity:
            peak_equity = balance

        drawdown = peak_equity - balance

        drawdown_percent = (
            drawdown / peak_equity * ONE_HUNDRED
            if peak_equity > ZERO
            else ZERO
        )

        if drawdown > maximum_drawdown:
            maximum_drawdown = drawdown
            maximum_drawdown_percent = drawdown_percent

        points.append(
            EquityPoint(
                timestamp=trade.exit_time,
                balance=balance,
                peak_equity=peak_equity,
                drawdown=drawdown,
                drawdown_percent=drawdown_percent,
                trade_id=trade.trade_id,
            )
        )

    return EquityCurve(
        initial_capital=initial_capital,
        final_equity=balance,
        points=tuple(points),
        maximum_drawdown=maximum_drawdown,
        maximum_drawdown_percent=maximum_drawdown_percent,
    )


def calculate_maximum_drawdown(
    equity_values: Iterable[Decimal],
) -> tuple[Decimal, Decimal]:
    """Calculate maximum peak-to-trough drawdown.

    Returns:
        A tuple containing:
        - Maximum drawdown in monetary units.
        - Maximum drawdown as a percentage of peak equity.
    """

    values = list(equity_values)

    if not values:
        raise ValueError("At least one equity value is required.")

    if any(value < ZERO for value in values):
        raise ValueError("Equity values cannot be negative.")

    peak_equity = values[0]
    maximum_drawdown = ZERO
    maximum_drawdown_percent = ZERO

    for value in values:
        if value > peak_equity:
            peak_equity = value

        drawdown = peak_equity - value

        drawdown_percent = (
            drawdown / peak_equity * ONE_HUNDRED
            if peak_equity > ZERO
            else ZERO
        )

        if drawdown > maximum_drawdown:
            maximum_drawdown = drawdown
            maximum_drawdown_percent = drawdown_percent

    return maximum_drawdown, maximum_drawdown_percent


def get_equity_values(
    curve: EquityCurve,
) -> tuple[Decimal, ...]:
    """Return balance values from an equity curve."""

    return tuple(
        point.balance
        for point in curve.points
    )


def get_drawdown_values(
    curve: EquityCurve,
) -> tuple[Decimal, ...]:
    """Return monetary drawdown values from an equity curve."""

    return tuple(
        point.drawdown
        for point in curve.points
)
      
