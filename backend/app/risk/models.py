"""Shared data models for UTIS decision and risk management."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal


SignalDirection = Literal["BUY", "SELL", "WAIT", "NO_TRADE"]
RiskStatus = Literal["PENDING", "APPROVED", "REJECTED"]


@dataclass(frozen=True)
class RiskProfile:
    """Configurable risk limits used by the risk engine."""

    risk_per_trade_percent: Decimal = Decimal("1.0")
    max_risk_per_trade_percent: Decimal = Decimal("2.0")
    max_portfolio_exposure_percent: Decimal = Decimal("20.0")
    max_drawdown_percent: Decimal = Decimal("10.0")
    minimum_reward_risk_ratio: Decimal = Decimal("1.5")
    maximum_open_positions: int = 10
    maximum_correlation: Decimal = Decimal("0.85")
    maximum_spread_bps: Decimal = Decimal("20")
    maximum_slippage_bps: Decimal = Decimal("10")
    require_stop_loss: bool = True

    def __post_init__(self) -> None:
        if not (
            Decimal("0")
            < self.risk_per_trade_percent
            <= self.max_risk_per_trade_percent
            <= Decimal("100")
        ):
            raise ValueError("Invalid per-trade risk percentage.")

        if not (
            Decimal("0")
            < self.max_portfolio_exposure_percent
            <= Decimal("100")
        ):
            raise ValueError("Portfolio exposure must be between 0 and 100.")

        if not (
            Decimal("0")
            < self.max_drawdown_percent
            <= Decimal("100")
        ):
            raise ValueError("Maximum drawdown must be between 0 and 100.")

        if self.minimum_reward_risk_ratio <= 0:
            raise ValueError("Minimum reward/risk ratio must be positive.")

        if self.maximum_open_positions < 1:
            raise ValueError("Maximum open positions must be at least 1.")

        if not (
            Decimal("-1")
            <= self.maximum_correlation
            <= Decimal("1")
        ):
            raise ValueError("Maximum correlation must be between -1 and 1.")

        if self.maximum_spread_bps < 0:
            raise ValueError("Maximum spread cannot be negative.")

        if self.maximum_slippage_bps < 0:
            raise ValueError("Maximum slippage cannot be negative.")


@dataclass(frozen=True)
class RiskContext:
    """Market and account information required for a risk evaluation."""

    symbol: str
    market: str
    timeframe: str
    direction: SignalDirection
    entry_price: Decimal | None
    stop_loss: Decimal | None
    take_profit: Decimal | None
    account_equity: Decimal
    available_capital: Decimal
    current_portfolio_exposure: Decimal = Decimal("0")
    open_positions: int = 0
    spread_bps: Decimal = Decimal("0")
    estimated_slippage_bps: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not self.market.strip():
            raise ValueError("Market cannot be empty.")

        if not self.timeframe.strip():
            raise ValueError("Timeframe cannot be empty.")

        if self.account_equity <= 0:
            raise ValueError("Account equity must be positive.")

        if self.available_capital < 0:
            raise ValueError("Available capital cannot be negative.")

        if self.current_portfolio_exposure < 0:
            raise ValueError("Portfolio exposure cannot be negative.")

        if self.open_positions < 0:
            raise ValueError("Open positions cannot be negative.")

        if self.spread_bps < 0 or self.estimated_slippage_bps < 0:
            raise ValueError("Spread and slippage cannot be negative.")

        if self.direction in ("BUY", "SELL"):
            if self.entry_price is None or self.entry_price <= 0:
                raise ValueError("BUY/SELL requires a positive entry price.")

            if self.stop_loss is None or self.stop_loss <= 0:
                raise ValueError("BUY/SELL requires a positive stop loss.")

        if self.entry_price is not None and self.entry_price <= 0:
            raise ValueError("Entry price must be positive when provided.")

        if self.stop_loss is not None and self.stop_loss <= 0:
            raise ValueError("Stop loss must be positive when provided.")

        if self.take_profit is not None and self.take_profit <= 0:
            raise ValueError("Take profit must be positive when provided.")


@dataclass(frozen=True)
class RiskAssessment:
    """Result returned by a risk validation component."""

    status: RiskStatus
    approved: bool
    reasons: tuple[str, ...] = ()
    risk_amount: Decimal | None = None
    position_size: Decimal | None = None
    reward_risk_ratio: Decimal | None = None

    def __post_init__(self) -> None:
        if self.status == "APPROVED" and not self.approved:
            raise ValueError("Approved status must have approved=True.")

        if self.status == "REJECTED" and self.approved:
            raise ValueError("Rejected status must have approved=False.")

        if self.risk_amount is not None and self.risk_amount < 0:
            raise ValueError("Risk amount cannot be negative.")

        if self.position_size is not None and self.position_size < 0:
            raise ValueError("Position size cannot be negative.")

        if (
            self.reward_risk_ratio is not None
            and self.reward_risk_ratio < 0
        ):
            raise ValueError("Reward/risk ratio cannot be negative.")
