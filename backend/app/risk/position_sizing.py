
"""Risk-based position sizing engine for UTIS."""

from dataclasses import dataclass
from decimal import Decimal

from app.risk.stop_loss import StopLossResult


@dataclass(frozen=True)
class PositionSizingConfig:
    """Configuration for risk-based position sizing."""

    risk_percent: Decimal = Decimal("1.0")
    maximum_risk_percent: Decimal = Decimal("2.0")
    maximum_position_value_percent: Decimal = Decimal("100.0")

    def __post_init__(self) -> None:
        values = (
            self.risk_percent,
            self.maximum_risk_percent,
            self.maximum_position_value_percent,
        )

        if not all(value.is_finite() for value in values):
            raise ValueError("Position sizing values must be finite.")

        if not (
            Decimal("0")
            < self.risk_percent
            <= self.maximum_risk_percent
            <= Decimal("100")
        ):
            raise ValueError("Invalid risk percentage limits.")

        if not (
            Decimal("0")
            < self.maximum_position_value_percent
            <= Decimal("100")
        ):
            raise ValueError(
                "Maximum position value must be between 0 and 100."
            )


@dataclass(frozen=True)
class PositionSizingResult:
    """Position quantity and risk calculation details."""

    direction: str
    entry_price: Decimal
    stop_loss_price: Decimal
    account_equity: Decimal
    risk_percent: Decimal
    risk_amount: Decimal
    risk_per_unit: Decimal
    position_size: Decimal
    position_value: Decimal
    maximum_position_value: Decimal
    actual_risk_amount: Decimal
    actual_risk_percent: Decimal

    def __post_init__(self) -> None:
        if self.direction not in ("BUY", "SELL"):
            raise ValueError("Direction must be BUY or SELL.")

        positive_values = (
            self.entry_price,
            self.stop_loss_price,
            self.account_equity,
            self.risk_percent,
            self.risk_amount,
            self.risk_per_unit,
            self.position_size,
            self.position_value,
            self.maximum_position_value,
            self.actual_risk_amount,
            self.actual_risk_percent,
        )

        if not all(value.is_finite() for value in positive_values):
            raise ValueError("Position sizing values must be finite.")

        if any(value <= 0 for value in positive_values):
            raise ValueError("Position sizing values must be positive.")

        if self.direction == "BUY":
            if self.stop_loss_price >= self.entry_price:
                raise ValueError("BUY stop loss must be below entry.")
        else:
            if self.stop_loss_price <= self.entry_price:
                raise ValueError("SELL stop loss must be above entry.")


def calculate_position_size(
    stop_loss: StopLossResult,
    account_equity: Decimal,
    config: PositionSizingConfig | None = None,
    available_capital: Decimal | None = None,
) -> PositionSizingResult:
    """
    Calculate position quantity from account risk and stop-loss distance.

    Risk amount:
        account equity * risk percentage / 100

    Position quantity:
        risk amount / risk per unit

    Position value is capped by available capital and the configured
    maximum position value percentage.

    This is a spot-style calculation. Contract multipliers, leverage,
    margin requirements, fees, and exchange lot-size rules are not
    included in this calculation.
    """

    if not isinstance(stop_loss, StopLossResult):
        raise TypeError("stop_loss must be a StopLossResult instance.")

    if isinstance(account_equity, bool) or not isinstance(
        account_equity, Decimal
    ):
        raise TypeError("account_equity must be a Decimal.")

    if not account_equity.is_finite() or account_equity <= 0:
        raise ValueError("Account equity must be finite and positive.")

    if available_capital is not None:
        if isinstance(available_capital, bool) or not isinstance(
            available_capital, Decimal
        ):
            raise TypeError("available_capital must be a Decimal.")

        if (
            not available_capital.is_finite()
            or available_capital <= 0
        ):
            raise ValueError(
                "Available capital must be finite and positive."
            )

        if available_capital > account_equity:
            raise ValueError(
                "Available capital cannot exceed account equity."
            )

    config = config or PositionSizingConfig()

    if stop_loss.direction not in ("BUY", "SELL"):
        raise ValueError("Unsupported trade direction.")

    entry = stop_loss.entry_price
    stop = stop_loss.stop_loss_price

    if not entry.is_finite() or not stop.is_finite():
        raise ValueError("Entry and stop-loss prices must be finite.")

    if entry <= 0 or stop <= 0:
        raise ValueError("Entry and stop-loss prices must be positive.")

    if stop_loss.direction == "BUY":
        risk_per_unit = entry - stop
    else:
        risk_per_unit = stop - entry

    if risk_per_unit <= 0:
        raise ValueError("Stop-loss distance must be positive.")

    risk_amount = (
        account_equity * config.risk_percent / Decimal("100")
    )

    raw_position_size = risk_amount / risk_per_unit

    capital_limit = (
        available_capital
        if available_capital is not None
        else account_equity
    )

    maximum_position_value = (
        capital_limit
        * config.maximum_position_value_percent
        / Decimal("100")
    )

    maximum_quantity = maximum_position_value / entry

    position_size = min(
        raw_position_size,
        maximum_quantity,
    )

    if position_size <= 0:
        raise ValueError("Calculated position size is not positive.")

    position_value = position_size * entry

    actual_risk_amount = position_size * risk_per_unit

    actual_risk_percent = (
        actual_risk_amount / account_equity
    ) * Decimal("100")

    return PositionSizingResult(
        direction=stop_loss.direction,
        entry_price=entry,
        stop_loss_price=stop,
        account_equity=account_equity,
        risk_percent=config.risk_percent,
        risk_amount=risk_amount,
        risk_per_unit=risk_per_unit,
        position_size=position_size,
        position_value=position_value,
        maximum_position_value=maximum_position_value,
        actual_risk_amount=actual_risk_amount,
        actual_risk_percent=actual_risk_percent,
  )
