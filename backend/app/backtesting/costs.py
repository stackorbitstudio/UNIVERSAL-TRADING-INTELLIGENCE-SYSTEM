
"""Execution cost calculations for UTIS historical backtesting.

Supports spread, slippage, and commission estimates for simulated trades.
All monetary calculations use Decimal to avoid floating-point errors.

This module estimates costs only. It does not execute live orders.
"""

from decimal import Decimal

from app.backtesting.models import BacktestConfig, ExecutionCost


ZERO = Decimal("0")
BASIS_POINTS = Decimal("10000")


def _validate_positive(value: Decimal, name: str) -> None:
    """Validate a strictly positive monetary or price value."""

    if value <= ZERO:
        raise ValueError(f"{name} must be positive.")


def _validate_non_negative(value: Decimal, name: str) -> None:
    """Validate a non-negative cost or rate."""

    if value < ZERO:
        raise ValueError(f"{name} cannot be negative.")


def spread_cost(
    price: Decimal,
    quantity: Decimal,
    spread_bps: Decimal,
) -> Decimal:
    """Estimate the full bid-ask spread cost for a position.

    The supplied spread_bps represents the full quoted spread in basis
    points. The estimated cost is quantity multiplied by price and spread.
    """

    _validate_positive(price, "Price")
    _validate_positive(quantity, "Quantity")
    _validate_non_negative(spread_bps, "Spread")

    return (
        price
        * quantity
        * spread_bps
        / BASIS_POINTS
    )


def slippage_cost(
    price: Decimal,
    quantity: Decimal,
    slippage_bps: Decimal,
) -> Decimal:
    """Estimate slippage cost for one execution."""

    _validate_positive(price, "Price")
    _validate_positive(quantity, "Quantity")
    _validate_non_negative(slippage_bps, "Slippage")

    return (
        price
        * quantity
        * slippage_bps
        / BASIS_POINTS
    )


def commission_cost(
    notional_value: Decimal,
    commission_percent: Decimal,
) -> Decimal:
    """Calculate commission on one execution's notional value."""

    _validate_positive(notional_value, "Notional value")
    _validate_non_negative(commission_percent, "Commission")

    return notional_value * commission_percent / Decimal("100")


def calculate_execution_cost(
    price: Decimal,
    quantity: Decimal,
    config: BacktestConfig,
    *,
    include_spread: bool = True,
    include_slippage: bool = True,
    include_commission: bool = True,
) -> ExecutionCost:
    """Calculate estimated costs for one side of a simulated execution.

    Call this for entry and exit separately when both executions incur
    costs. Do not pass the round-trip spread or commission twice.
    """

    _validate_positive(price, "Price")
    _validate_positive(quantity, "Quantity")

    notional_value = price * quantity

    spread = (
        spread_cost(price, quantity, config.spread_bps)
        if include_spread
        else ZERO
    )

    slippage = (
        slippage_cost(price, quantity, config.slippage_bps)
        if include_slippage
        else ZERO
    )

    commission = (
        commission_cost(notional_value, config.commission_percent)
        if include_commission
        else ZERO
    )

    return ExecutionCost(
        spread=spread,
        slippage=slippage,
        commission=commission,
    )


def calculate_round_trip_cost(
    entry_price: Decimal,
    exit_price: Decimal,
    quantity: Decimal,
    config: BacktestConfig,
) -> ExecutionCost:
    """Calculate combined estimated entry and exit execution costs."""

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

    return ExecutionCost(
        spread=entry_cost.spread + exit_cost.spread,
        slippage=entry_cost.slippage + exit_cost.slippage,
        commission=entry_cost.commission + exit_cost.commission,
      )
  
