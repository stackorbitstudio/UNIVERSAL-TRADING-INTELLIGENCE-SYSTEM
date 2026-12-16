
"""Trade transaction cost calculation and validation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal


BPS_DIVISOR = Decimal("10000")


def _validate_decimal(value: Decimal, name: str) -> None:
    """Ensure a value is a finite Decimal."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class TradeCostConfig:
    """Estimated transaction cost assumptions."""

    commission_bps_per_side: Decimal = Decimal("5")
    spread_bps: Decimal = Decimal("10")
    slippage_bps_per_side: Decimal = Decimal("5")
    maximum_total_cost_percent: Decimal = Decimal("1.0")

    def __post_init__(self) -> None:
        values = (
            ("commission_bps_per_side", self.commission_bps_per_side),
            ("spread_bps", self.spread_bps),
            ("slippage_bps_per_side", self.slippage_bps_per_side),
            ("maximum_total_cost_percent", self.maximum_total_cost_percent),
        )

        for name, value in values:
            _validate_decimal(value, name)

            if value < 0:
                raise ValueError(f"{name} cannot be negative.")

        if self.maximum_total_cost_percent <= 0:
            raise ValueError(
                "Maximum total cost percentage must be positive."
            )


@dataclass(frozen=True)
class TradeCostResult:
    """Detailed estimated cost breakdown for a round-trip trade."""

    entry_notional: Decimal
    exit_notional: Decimal
    reference_notional: Decimal
    entry_commission: Decimal
    exit_commission: Decimal
    total_commission: Decimal
    spread_cost: Decimal
    entry_slippage_cost: Decimal
    exit_slippage_cost: Decimal
    total_slippage_cost: Decimal
    total_transaction_cost: Decimal
    total_cost_percent: Decimal
    maximum_allowed_cost_percent: Decimal
    gross_profit_loss: Decimal | None
    net_profit_loss: Decimal | None
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        decimal_values = (
            self.entry_notional,
            self.exit_notional,
            self.reference_notional,
            self.entry_commission,
            self.exit_commission,
            self.total_commission,
            self.spread_cost,
            self.entry_slippage_cost,
            self.exit_slippage_cost,
            self.total_slippage_cost,
            self.total_transaction_cost,
            self.total_cost_percent,
            self.maximum_allowed_cost_percent,
        )

        for value in decimal_values:
            _validate_decimal(value, "trade cost result value")

        if self.entry_notional <= 0 or self.exit_notional <= 0:
            raise ValueError("Entry and exit notionals must be positive.")

        if self.reference_notional <= 0:
            raise ValueError("Reference notional must be positive.")

        if any(value < 0 for value in decimal_values[3:]):
            raise ValueError("Cost result values cannot be negative.")

        if self.maximum_allowed_cost_percent <= 0:
            raise ValueError("Maximum allowed cost must be positive.")

        if self.gross_profit_loss is not None:
            _validate_decimal(
                self.gross_profit_loss,
                "gross_profit_loss",
            )

        if self.net_profit_loss is not None:
            _validate_decimal(
                self.net_profit_loss,
                "net_profit_loss",
            )

        if (
            self.gross_profit_loss is None
            and self.net_profit_loss is not None
        ):
            raise ValueError(
                "Net profit/loss requires gross profit/loss."
            )

        if self.gross_profit_loss is not None:
            expected_net = (
                self.gross_profit_loss - self.total_transaction_cost
            )

            if self.net_profit_loss != expected_net:
                raise ValueError("Net profit/loss is inconsistent.")

        expected_commission = (
            self.entry_commission + self.exit_commission
        )

        if self.total_commission != expected_commission:
            raise ValueError("Total commission is inconsistent.")

        expected_slippage = (
            self.entry_slippage_cost + self.exit_slippage_cost
        )

        if self.total_slippage_cost != expected_slippage:
            raise ValueError("Total slippage cost is inconsistent.")

        expected_total = (
            self.total_commission
            + self.spread_cost
            + self.total_slippage_cost
        )

        if self.total_transaction_cost != expected_total:
            raise ValueError("Total transaction cost is inconsistent.")

        expected_percent = (
            self.total_transaction_cost
            / self.reference_notional
        ) * Decimal("100")

        if self.total_cost_percent != expected_percent:
            raise ValueError("Total cost percentage is inconsistent.")

        expected_approved = (
            self.total_cost_percent
            <= self.maximum_allowed_cost_percent
        )

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        if self.approved != expected_approved:
            raise ValueError("Cost approval status is inconsistent.")

        if self.approved and self.reasons:
            raise ValueError(
                "Approved cost results cannot contain rejection reasons."
            )


def calculate_trade_costs(
    entry_notional: Decimal,
    exit_notional: Decimal,
    config: TradeCostConfig | None = None,
    gross_profit_loss: Decimal | None = None,
) -> TradeCostResult:
    """
    Estimate round-trip commission, spread and slippage costs.

    Entry and exit notionals must use the same currency.

    Commission and slippage are charged independently on each side.
    spread_bps represents the full quoted bid-ask spread; half of it
    is applied to each side of a midpoint-based execution estimate.

    Gross profit/loss, when supplied, must be measured before these
    transaction costs. The function does not include funding,
    borrowing interest, taxes, exchange-specific rebates or conversion.
    """

    _validate_decimal(entry_notional, "entry_notional")
    _validate_decimal(exit_notional, "exit_notional")

    if entry_notional <= 0:
        raise ValueError("Entry notional must be positive.")

    if exit_notional <= 0:
        raise ValueError("Exit notional must be positive.")

    if gross_profit_loss is not None:
        _validate_decimal(gross_profit_loss, "gross_profit_loss")

    config = config or TradeCostConfig()

    entry_commission = (
        entry_notional
        * config.commission_bps_per_side
        / BPS_DIVISOR
    )

    exit_commission = (
        exit_notional
        * config.commission_bps_per_side
        / BPS_DIVISOR
    )

    total_commission = entry_commission + exit_commission

    spread_cost = (
        (entry_notional + exit_notional)
        * config.spread_bps
        / (Decimal("2") * BPS_DIVISOR)
    )

    entry_slippage_cost = (
        entry_notional
        * config.slippage_bps_per_side
        / BPS_DIVISOR
    )

    exit_slippage_cost = (
        exit_notional
        * config.slippage_bps_per_side
        / BPS_DIVISOR
    )

    total_slippage_cost = (
        entry_slippage_cost + exit_slippage_cost
    )

    total_transaction_cost = (
        total_commission
        + spread_cost
        + total_slippage_cost
    )

    reference_notional = (
        entry_notional + exit_notional
    ) / Decimal("2")

    total_cost_percent = (
        total_transaction_cost / reference_notional
    ) * Decimal("100")

    net_profit_loss = (
        gross_profit_loss - total_transaction_cost
        if gross_profit_loss is not None
        else None
    )

    approved = (
        total_cost_percent
        <= config.maximum_total_cost_percent
    )

    reasons: list[str] = []

    if not approved:
        reasons.append(
            "Estimated round-trip transaction cost exceeds the configured limit."
        )

    return TradeCostResult(
        entry_notional=entry_notional,
        exit_notional=exit_notional,
        reference_notional=reference_notional,
        entry_commission=entry_commission,
        exit_commission=exit_commission,
        total_commission=total_commission,
        spread_cost=spread_cost,
        entry_slippage_cost=entry_slippage_cost,
        exit_slippage_cost=exit_slippage_cost,
        total_slippage_cost=total_slippage_cost,
        total_transaction_cost=total_transaction_cost,
        total_cost_percent=total_cost_percent,
        maximum_allowed_cost_percent=(
            config.maximum_total_cost_percent
        ),
        gross_profit_loss=gross_profit_loss,
        net_profit_loss=net_profit_loss,
        approved=approved,
        reasons=tuple(reasons),
  )
              
