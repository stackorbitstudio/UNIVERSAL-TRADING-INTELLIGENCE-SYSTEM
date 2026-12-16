
"""Market liquidity measurement and validation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence


def _validate_decimal(value: Decimal, name: str) -> None:
    """Ensure a value is a finite Decimal."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class LiquidityObservation:
    """One market observation containing quote and traded volume data."""

    bid_price: Decimal
    ask_price: Decimal
    reference_price: Decimal
    traded_volume: Decimal

    def __post_init__(self) -> None:
        for name, value in (
            ("bid_price", self.bid_price),
            ("ask_price", self.ask_price),
            ("reference_price", self.reference_price),
            ("traded_volume", self.traded_volume),
        ):
            _validate_decimal(value, name)

        if self.bid_price <= 0:
            raise ValueError("Bid price must be positive.")

        if self.ask_price <= 0:
            raise ValueError("Ask price must be positive.")

        if self.reference_price <= 0:
            raise ValueError("Reference price must be positive.")

        if self.ask_price < self.bid_price:
            raise ValueError("Ask price cannot be below bid price.")

        if self.traded_volume < 0:
            raise ValueError("Traded volume cannot be negative.")

    @property
    def midpoint(self) -> Decimal:
        """Return the bid-ask midpoint."""
        return (self.bid_price + self.ask_price) / Decimal("2")

    @property
    def spread_bps(self) -> Decimal:
        """Return bid-ask spread in basis points."""
        midpoint = self.midpoint

        return (
            (self.ask_price - self.bid_price)
            / midpoint
        ) * Decimal("10000")

    @property
    def traded_value(self) -> Decimal:
        """Estimate traded notional value in quote currency."""
        return self.traded_volume * self.reference_price


@dataclass(frozen=True)
class LiquidityConfig:
    """Configurable market liquidity limits."""

    maximum_spread_bps: Decimal = Decimal("20")
    minimum_average_traded_value: Decimal = Decimal("100000")
    maximum_order_participation_percent: Decimal = Decimal("5")
    minimum_observations: int = 5

    def __post_init__(self) -> None:
        for name, value in (
            ("maximum_spread_bps", self.maximum_spread_bps),
            (
                "minimum_average_traded_value",
                self.minimum_average_traded_value,
            ),
            (
                "maximum_order_participation_percent",
                self.maximum_order_participation_percent,
            ),
        ):
            _validate_decimal(value, name)

        if self.maximum_spread_bps < 0:
            raise ValueError("Maximum spread cannot be negative.")

        if self.minimum_average_traded_value <= 0:
            raise ValueError(
                "Minimum average traded value must be positive."
            )

        if not (
            Decimal("0")
            < self.maximum_order_participation_percent
            <= Decimal("100")
        ):
            raise ValueError(
                "Order participation must be greater than 0 and at most 100."
            )

        if (
            isinstance(self.minimum_observations, bool)
            or not isinstance(self.minimum_observations, int)
            or self.minimum_observations < 1
        ):
            raise ValueError(
                "Minimum observations must be a positive integer."
            )


@dataclass(frozen=True)
class LiquidityResult:
    """Liquidity measurements and proposed-order assessment."""

    observations: int
    current_spread_bps: Decimal
    average_spread_bps: Decimal
    average_traded_value: Decimal
    proposed_order_value: Decimal
    order_participation_percent: Decimal
    maximum_allowed_spread_bps: Decimal
    minimum_required_traded_value: Decimal
    maximum_allowed_participation_percent: Decimal
    spread_acceptable: bool
    volume_acceptable: bool
    participation_acceptable: bool
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        decimal_values = (
            self.current_spread_bps,
            self.average_spread_bps,
            self.average_traded_value,
            self.proposed_order_value,
            self.order_participation_percent,
            self.maximum_allowed_spread_bps,
            self.minimum_required_traded_value,
            self.maximum_allowed_participation_percent,
        )

        for value in decimal_values:
            _validate_decimal(value, "liquidity result value")

        if self.observations < 1:
            raise ValueError("At least one observation is required.")

        if any(value < 0 for value in decimal_values):
            raise ValueError("Liquidity result values cannot be negative.")

        if self.minimum_required_traded_value <= 0:
            raise ValueError(
                "Minimum required traded value must be positive."
            )

        if self.maximum_allowed_participation_percent <= 0:
            raise ValueError(
                "Maximum participation must be positive."
            )

        if not all(
            isinstance(value, bool)
            for value in (
                self.spread_acceptable,
                self.volume_acceptable,
                self.participation_acceptable,
                self.approved,
            )
        ):
            raise TypeError("Liquidity status fields must be booleans.")

        expected_spread = (
            self.current_spread_bps <= self.maximum_allowed_spread_bps
        )
        expected_volume = (
            self.average_traded_value
            >= self.minimum_required_traded_value
        )
        expected_participation = (
            self.order_participation_percent
            <= self.maximum_allowed_participation_percent
        )

        if self.spread_acceptable != expected_spread:
            raise ValueError("Spread status is inconsistent.")

        if self.volume_acceptable != expected_volume:
            raise ValueError("Volume status is inconsistent.")

        if self.participation_acceptable != expected_participation:
            raise ValueError("Participation status is inconsistent.")

        expected_approved = (
            expected_spread
            and expected_volume
            and expected_participation
        )

        if self.approved != expected_approved:
            raise ValueError("Liquidity approval status is inconsistent.")

        if self.approved and self.reasons:
            raise ValueError(
                "Approved liquidity results cannot contain rejection reasons."
            )


def assess_liquidity(
    observations: Sequence[LiquidityObservation],
    proposed_order_value: Decimal,
    config: LiquidityConfig | None = None,
) -> LiquidityResult:
    """
    Assess spread, traded value and proposed-order participation.

    All traded values and the proposed order value must use the same
    quote or account currency.

    Observations should represent comparable market intervals.
    This function does not fetch order-book depth, estimate market impact,
    convert currencies, or guarantee that an order can be filled.
    """

    if isinstance(observations, (str, bytes)):
        raise TypeError(
            "observations must be a sequence of LiquidityObservation values."
        )

    if not isinstance(observations, Sequence):
        raise TypeError(
            "observations must be a sequence of LiquidityObservation values."
        )

    if any(
        not isinstance(item, LiquidityObservation)
        for item in observations
    ):
        raise TypeError(
            "Every observation must be a LiquidityObservation."
        )

    _validate_decimal(proposed_order_value, "proposed_order_value")

    if proposed_order_value < 0:
        raise ValueError("Proposed order value cannot be negative.")

    config = config or LiquidityConfig()

    if len(observations) < config.minimum_observations:
        raise ValueError(
            "Insufficient observations for liquidity assessment."
        )

    current = observations[-1]

    current_spread_bps = current.spread_bps

    average_spread_bps = (
        sum(
            (item.spread_bps for item in observations),
            Decimal("0"),
        )
        / Decimal(len(observations))
    )

    average_traded_value = (
        sum(
            (item.traded_value for item in observations),
            Decimal("0"),
        )
        / Decimal(len(observations))
    )

    if average_traded_value <= 0:
        order_participation_percent = (
            Decimal("100") if proposed_order_value > 0
            else Decimal("0")
        )
    else:
        order_participation_percent = (
            proposed_order_value / average_traded_value
        ) * Decimal("100")

    spread_acceptable = (
        current_spread_bps <= config.maximum_spread_bps
    )

    volume_acceptable = (
        average_traded_value
        >= config.minimum_average_traded_value
    )

    participation_acceptable = (
        order_participation_percent
        <= config.maximum_order_participation_percent
    )

    reasons: list[str] = []

    if not spread_acceptable:
        reasons.append(
            "Current bid-ask spread exceeds the configured limit."
        )

    if not volume_acceptable:
        reasons.append(
            "Average traded value is below the required minimum."
        )

    if not participation_acceptable:
        reasons.append(
            "Proposed order is too large relative to average traded value."
        )

    return LiquidityResult(
        observations=len(observations),
        current_spread_bps=current_spread_bps,
        average_spread_bps=average_spread_bps,
        average_traded_value=average_traded_value,
        proposed_order_value=proposed_order_value,
        order_participation_percent=order_participation_percent,
        maximum_allowed_spread_bps=config.maximum_spread_bps,
        minimum_required_traded_value=(
            config.minimum_average_traded_value
        ),
        maximum_allowed_participation_percent=(
            config.maximum_order_participation_percent
        ),
        spread_acceptable=spread_acceptable,
        volume_acceptable=volume_acceptable,
        participation_acceptable=participation_acceptable,
        approved=not reasons,
        reasons=tuple(reasons),
      )
      
