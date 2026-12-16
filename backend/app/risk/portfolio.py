
"""Portfolio-level risk assessment for the UTIS trading system."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.risk.exposure import (
    ExposureConfig,
    ExposurePosition,
    ExposureResult,
    calculate_exposure,
)


@dataclass(frozen=True)
class PortfolioRiskConfig:
    """Configuration for portfolio-level risk checks."""

    exposure_config: ExposureConfig = ExposureConfig()

    def __post_init__(self) -> None:
        if not isinstance(self.exposure_config, ExposureConfig):
            raise TypeError(
                "exposure_config must be an ExposureConfig instance."
            )


@dataclass(frozen=True)
class PortfolioAssessment:
    """Combined portfolio risk assessment."""

    exposure_result: ExposureResult
    account_currency: str
    existing_position_count: int
    proposed_position_included: bool
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.exposure_result, ExposureResult):
            raise TypeError(
                "exposure_result must be an ExposureResult instance."
            )

        if not isinstance(self.account_currency, str):
            raise TypeError("account_currency must be a string.")

        if not self.account_currency.strip():
            raise ValueError("account_currency cannot be empty.")

        if self.existing_position_count < 0:
            raise ValueError("Position count cannot be negative.")

        if not isinstance(self.proposed_position_included, bool):
            raise TypeError(
                "proposed_position_included must be a boolean."
            )

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        if self.approved != self.exposure_result.approved:
            raise ValueError(
                "Portfolio approval must match exposure approval."
            )

        if self.approved and self.reasons:
            raise ValueError(
                "Approved portfolios cannot contain rejection reasons."
            )

        if not self.approved and not self.reasons:
            raise ValueError(
                "Rejected portfolios must include a reason."
            )


def assess_portfolio(
    account_equity: Decimal,
    existing_positions: Sequence[ExposurePosition],
    proposed_position: ExposurePosition | None = None,
    *,
    account_currency: str = "USD",
    config: PortfolioRiskConfig | None = None,
) -> PortfolioAssessment:
    """
    Assess total portfolio exposure and open-position limits.

    All position notional values and account equity must already
    use the same account currency.

    This function does not place orders, manage margin, convert
    currencies, or connect to an exchange or broker.
    """

    if not isinstance(account_currency, str):
        raise TypeError("account_currency must be a string.")

    if not account_currency.strip():
        raise ValueError("account_currency cannot be empty.")

    if config is None:
        config = PortfolioRiskConfig()
    elif not isinstance(config, PortfolioRiskConfig):
        raise TypeError(
            "config must be a PortfolioRiskConfig instance."
        )

    if isinstance(existing_positions, (str, bytes)):
        raise TypeError(
            "existing_positions must be a sequence of positions."
        )

    if not isinstance(existing_positions, Sequence):
        raise TypeError(
            "existing_positions must be a sequence."
        )

    exposure_result = calculate_exposure(
        account_equity=account_equity,
        existing_positions=existing_positions,
        proposed_position=proposed_position,
        config=config.exposure_config,
    )

    reasons = exposure_result.reasons

    return PortfolioAssessment(
        exposure_result=exposure_result,
        account_currency=account_currency.strip().upper(),
        existing_position_count=len(existing_positions),
        proposed_position_included=proposed_position is not None,
        approved=exposure_result.approved,
        reasons=reasons,
)
  
