
"""Reward/risk calculation and validation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal

from app.risk.stop_loss import StopLossResult
from app.risk.take_profit import TakeProfitResult


@dataclass(frozen=True)
class RewardRiskConfig:
    """Configuration for reward/risk validation."""

    minimum_ratio: Decimal = Decimal("1.5")
    maximum_ratio: Decimal = Decimal("10.0")

    def __post_init__(self) -> None:
        if not self.minimum_ratio.is_finite():
            raise ValueError("Minimum ratio must be finite.")

        if not self.maximum_ratio.is_finite():
            raise ValueError("Maximum ratio must be finite.")

        if not (
            Decimal("0")
            < self.minimum_ratio
            <= self.maximum_ratio
        ):
            raise ValueError("Invalid reward/risk limits.")


@dataclass(frozen=True)
class RewardRiskResult:
    """Calculated reward/risk ratio and validation status."""

    direction: str
    entry_price: Decimal
    stop_loss_price: Decimal
    take_profit_price: Decimal
    risk_distance: Decimal
    reward_distance: Decimal
    ratio: Decimal
    minimum_required_ratio: Decimal
    maximum_allowed_ratio: Decimal
    acceptable: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.direction not in ("BUY", "SELL"):
            raise ValueError("Direction must be BUY or SELL.")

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

        if self.ratio <= 0:
            raise ValueError("Reward/risk ratio must be positive.")

        if self.direction == "BUY":
            if self.stop_loss_price >= self.entry_price:
                raise ValueError("BUY stop loss must be below entry.")

            if self.take_profit_price <= self.entry_price:
                raise ValueError("BUY take profit must be above entry.")

        else:
            if self.stop_loss_price <= self.entry_price:
                raise ValueError("SELL stop loss must be above entry.")

            if self.take_profit_price >= self.entry_price:
                raise ValueError("SELL take profit must be below entry.")


def calculate_reward_risk(
    stop_loss: StopLossResult,
    take_profit: TakeProfitResult,
    config: RewardRiskConfig | None = None,
) -> RewardRiskResult:
    """
    Calculate and validate the reward/risk ratio.

    BUY:
        Risk = entry - stop loss
        Reward = take profit - entry

    SELL:
        Risk = stop loss - entry
        Reward = entry - take profit

    This module evaluates trade parameters only.
    It does not execute or place trading orders.
    """

    if not isinstance(stop_loss, StopLossResult):
        raise TypeError(
            "stop_loss must be a StopLossResult instance."
        )

    if not isinstance(take_profit, TakeProfitResult):
        raise TypeError(
            "take_profit must be a TakeProfitResult instance."
        )

    config = config or RewardRiskConfig()

    if stop_loss.direction != take_profit.direction:
        raise ValueError(
            "Stop-loss and take-profit directions must match."
        )

    if stop_loss.entry_price != take_profit.entry_price:
        raise ValueError(
            "Stop-loss and take-profit entry prices must match."
        )

    if stop_loss.stop_loss_price != take_profit.stop_loss_price:
        raise ValueError(
            "Stop-loss prices must match."
        )

    direction = stop_loss.direction
    entry = stop_loss.entry_price
    stop = stop_loss.stop_loss_price
    target = take_profit.take_profit_price

    if direction == "BUY":
        risk_distance = entry - stop
        reward_distance = target - entry
    elif direction == "SELL":
        risk_distance = stop - entry
        reward_distance = entry - target
    else:
        raise ValueError("Unsupported trade direction.")

    if risk_distance <= 0:
        raise ValueError("Risk distance must be positive.")

    if reward_distance <= 0:
        raise ValueError("Reward distance must be positive.")

    ratio = reward_distance / risk_distance

    reasons: list[str] = []

    if ratio < config.minimum_ratio:
        reasons.append(
            "Reward/risk ratio is below the minimum requirement."
        )

    if ratio > config.maximum_ratio:
        reasons.append(
            "Reward/risk ratio exceeds the configured maximum."
        )

    acceptable = (
        config.minimum_ratio
        <= ratio
        <= config.maximum_ratio
    )

    if acceptable:
        reasons.append(
            "Reward/risk ratio passed configured limits."
        )

    return RewardRiskResult(
        direction=direction,
        entry_price=entry,
        stop_loss_price=stop,
        take_profit_price=target,
        risk_distance=risk_distance,
        reward_distance=reward_distance,
        ratio=ratio,
        minimum_required_ratio=config.minimum_ratio,
        maximum_allowed_ratio=config.maximum_ratio,
        acceptable=acceptable,
        reasons=tuple(reasons),
  )
  
