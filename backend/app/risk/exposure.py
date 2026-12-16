
"""Portfolio exposure calculation and validation for UTIS."""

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
class ExposurePosition:
    """A currently open or proposed spot-style position."""

    symbol: str
    market: str
    direction: str
    quantity: Decimal
    entry_price: Decimal

    def __post_init__(self) -> None:
        if not isinstance(self.symbol, str) or not self.symbol.strip():
            raise ValueError("Position symbol cannot be empty.")

        if not isinstance(self.market, str) or not self.market.strip():
            raise ValueError("Position market cannot be empty.")

        if self.direction not in ("BUY", "SELL"):
            raise ValueError("Direction must be BUY or SELL.")

        _validate_decimal(self.quantity, "quantity")
        _validate_decimal(self.entry_price, "entry_price")

        if self.quantity <= 0:
            raise ValueError("Position quantity must be positive.")

        if self.entry_price <= 0:
            raise ValueError("Entry price must be positive.")

    @property
    def exposure_value(self) -> Decimal:
        """Return the absolute spot-style notional value."""
        return self.quantity * self.entry_price


@dataclass(frozen=True)
class ExposureConfig:
    """Portfolio exposure and position-count limits."""

    maximum_total_exposure_percent: Decimal = Decimal("20.0")
    maximum_open_positions: int = 10

    def __post_init__(self) -> None:
        _validate_decimal(
            self.maximum_total_exposure_percent,
            "maximum_total_exposure_percent",
        )

        if not (
            Decimal("0")
            < self.maximum_total_exposure_percent
            <= Decimal("100")
        ):
            raise ValueError(
                "Maximum total exposure must be between 0 and 100."
            )

        if (
            isinstance(self.maximum_open_positions, bool)
            or not isinstance(self.maximum_open_positions, int)
            or self.maximum_open_positions < 1
        ):
            raise ValueError(
                "Maximum open positions must be a positive integer."
            )


@dataclass(frozen=True)
class ExposureResult:
    """Detailed result of a portfolio exposure assessment."""

    account_equity: Decimal
    existing_exposure: Decimal
    proposed_exposure: Decimal
    total_exposure: Decimal
    total_exposure_percent: Decimal
    maximum_allowed_exposure: Decimal
    remaining_exposure: Decimal
    open_positions: int
    resulting_open_positions: int
    maximum_open_positions: int
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        values = (
            self.account_equity,
            self.existing_exposure,
            self.proposed_exposure,
            self.total_exposure,
            self.total_exposure_percent,
            self.maximum_allowed_exposure,
            self.remaining_exposure,
        )

        for value in values:
            _validate_decimal(value, "exposure result value")

        if self.account_equity <= 0:
            raise ValueError("Account equity must be positive.")

        if any(value < 0 for value in values[1:]):
            raise ValueError("Exposure result values cannot be negative.")

        if self.open_positions < 0 or self.resulting_open_positions < 0:
            raise ValueError("Position counts cannot be negative.")

        if self.maximum_open_positions < 1:
            raise ValueError("Maximum open positions must be positive.")

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        if self.approved and self.reasons:
            raise ValueError("Approved results cannot contain rejection reasons.")


def calculate_exposure(
    account_equity: Decimal,
    existing_positions: Sequence[ExposurePosition],
    proposed_position: ExposurePosition | None = None,
    config: ExposureConfig | None = None,
) -> ExposureResult:
    """
    Calculate and validate total portfolio exposure.

    Exposure is calculated as quantity multiplied by entry price.
    All position values must already be expressed in the same
    account currency.

    This is a spot-style notional calculation. It does not calculate
    leveraged forex exposure, contract multipliers, margin, or
    currency conversion.
    """

    _validate_decimal(account_equity, "account_equity")

    if account_equity <= 0:
        raise ValueError("Account equity must be positive.")

    if isinstance(existing_positions, (str, bytes)):
        raise TypeError("existing_positions must be a sequence of positions.")

    if not isinstance(existing_positions, Sequence):
        raise TypeError("existing_positions must be a sequence.")

    if any(
        not isinstance(position, ExposurePosition)
        for position in existing_positions
    ):
        raise TypeError(
            "Every existing position must be an ExposurePosition."
        )

    if proposed_position is not None and not isinstance(
        proposed_position, ExposurePosition
    ):
        raise TypeError(
            "proposed_position must be an ExposurePosition or None."
        )

    config = config or ExposureConfig()

    existing_exposure = sum(
        (position.exposure_value for position in existing_positions),
        Decimal("0"),
    )

    proposed_exposure = (
        proposed_position.exposure_value
        if proposed_position is not None
        else Decimal("0")
    )

    total_exposure = existing_exposure + proposed_exposure

    total_exposure_percent = (
        total_exposure / account_equity
    ) * Decimal("100")

    maximum_allowed_exposure = (
        account_equity
        * config.maximum_total_exposure_percent
        / Decimal("100")
    )

    remaining_exposure = max(
        Decimal("0"),
        maximum_allowed_exposure - existing_exposure,
    )

    open_positions = len(existing_positions)
    resulting_open_positions = (
        open_positions + (1 if proposed_position is not None else 0)
    )

    reasons: list[str] = []

    if total_exposure > maximum_allowed_exposure:
        reasons.append(
            "Total portfolio exposure exceeds the configured limit."
        )

    if resulting_open_positions > config.maximum_open_positions:
        reasons.append(
            "Maximum number of open positions would be exceeded."
        )

    return ExposureResult(
        account_equity=account_equity,
        existing_exposure=existing_exposure,
        proposed_exposure=proposed_exposure,
        total_exposure=total_exposure,
        total_exposure_percent=total_exposure_percent,
        maximum_allowed_exposure=maximum_allowed_exposure,
        remaining_exposure=remaining_exposure,
        open_positions=open_positions,
        resulting_open_positions=resulting_open_positions,
        maximum_open_positions=config.maximum_open_positions,
        approved=not reasons,
        reasons=tuple(reasons),
    )
    
