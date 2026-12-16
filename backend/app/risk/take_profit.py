
"""Reward/risk-based take-profit calculation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from app.risk.stop_loss import StopLossResult


TradeDirection = Literal["BUY", "SELL"]


@dataclass(frozen=True)
class TakeProfitConfig:
    """Configuration for take-profit calculation."""

    reward_risk_ratio: Decimal = Decimal("2.0")
    minimum_reward_risk_ratio: Decimal = Decimal("1.0")
    maximum_reward_risk_ratio: Decimal = Decimal("10.0")

    def __post_init__(self) -> None:
        if not self.reward_risk_ratio.is_finite():
            raise ValueError("Reward/risk ratio must be finite.")

        if not self.minimum_reward_risk_ratio.is_finite():
            raise ValueError("Minimum ratio must be finite.")

        if not self.maximum_reward_risk_ratio.is_finite():
            raise ValueError("Maximum ratio must be finite.")

        if not (
            Decimal("0")
            < self.minimum_reward_risk_ratio
            <= self.reward_risk_ratio
            <= self.maximum_reward_risk_ratio
        ):
            raise ValueError("Invalid reward/risk ratio limits.")


@dataclass(frozen=True)
class TakeProfitResult:
    """Calculated take-profit price and supporting information."""

    direction: TradeDirection
    entry_price: Decimal
    stop_loss_price: Decimal
    take_profit_price: Decimal
    risk_distance: Decimal
    reward_distance: Decimal
    reward_risk_ratio: Decimal
    method: str = "REWARD_RISK"

    def __post_init__(self) -> None:
        if self.entry_price <= 0:
            raise ValueError("Entry price must be positive.")

        if self.stop_loss_price <= 0:
            raise ValueError("Stop-loss price must be positive.")

        if self.take_profit_price <= 0:
            raise ValueError("Take-profit price must be positive.")

        if self.risk_distance <= 0:
            raise ValueError("Risk distance must be positive.")

        if self.reward_distance <= 0:
            raise ValueError("Reward distance must be positive.")

        if self.reward_risk_ratio <= 0:
            raise ValueError("Reward/risk ratio must be positive.")

        if self.direction == "BUY":
            if self.stop_loss_price >= self.entry_price:
                raise ValueError("BUY stop loss must be below entry.")

            if self.take_profit_price <= self.entry_price:
                raise ValueError("BUY take profit must be above entry.")

        elif self.direction == "SELL":
            if self.stop_loss_price <= self.entry_price:
                raise ValueError("SELL stop loss must be above entry.")

            if self.take_profit_price >= self.entry_price:
                raise ValueError("SELL take profit must be below entry.")


def calculate_take_profit(
    stop_loss: StopLossResult,
    config: TakeProfitConfig | None = None,
) -> TakeProfitResult:
    """
    Calculate take-profit from an existing stop-loss result.

    BUY:
        Take profit = entry + (risk distance * ratio)

    SELL:
        Take profit = entry - (risk distance * ratio)

    This function calculates prices only. It does not
    execute orders or guarantee that a target will be reached.
    """

    if not isinstance(stop_loss, StopLossResult):
        raise TypeError("stop_loss must be a StopLossResult instance.")

    config = config or TakeProfitConfig()

    entry = stop_loss.entry_price
    stop = stop_loss.stop_loss_price
    direction = stop_loss.direction

    if direction not in ("BUY", "SELL"):
        raise ValueError("Unsupported trade direction.")

    if direction == "BUY":
        risk_distance = entry - stop
    else:
        risk_distance = stop - entry

    if risk_distance <= 0:
        raise ValueError("Invalid stop-loss distance.")

    reward_distance = (
        risk_distance * config.reward_risk_ratio
    )

    if direction == "BUY":
        target_price = entry + reward_distance
    else:
        target_price = entry - reward_distance

    if target_price <= 0:
        raise ValueError("Calculated take-profit price is invalid.")

    actual_reward_distance = abs(target_price - entry)

    actual_ratio = (
        actual_reward_distance / risk_distance
    )

    return TakeProfitResult(
        direction=direction,
        entry_price=entry,
        stop_loss_price=stop,
        take_profit_price=target_price,
        risk_distance=risk_distance,
        reward_distance=actual_reward_distance,
        reward_risk_ratio=actual_ratio,
  )
  
