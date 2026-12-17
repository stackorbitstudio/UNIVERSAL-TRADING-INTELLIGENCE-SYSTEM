
"""Shared domain models for the UTIS backtesting engine.

These models describe historical backtest configuration, simulated trades,
execution costs, and performance results.

Backtesting is for research and signal evaluation only.
It does not execute live trades.
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Literal

from app.analysis.models import AnalysisInput


TradeDirection = Literal["BUY", "SELL"]
TradeStatus = Literal["OPEN", "CLOSED", "REJECTED"]
ExitReason = Literal[
    "STOP_LOSS",
    "TAKE_PROFIT",
    "END_OF_DATA",
    "SIGNAL_INVALIDATED",
]


@dataclass(frozen=True)
class BacktestConfig:
    """Configuration for one historical backtest run."""

    initial_capital: Decimal = Decimal("10000")
    risk_per_trade_percent: Decimal = Decimal("1")
    commission_percent: Decimal = Decimal("0")
    spread_bps: Decimal = Decimal("0")
    slippage_bps: Decimal = Decimal("0")
    maximum_open_positions: int = 1
    allow_overlapping_positions: bool = False

    def __post_init__(self) -> None:
        if self.initial_capital <= 0:
            raise ValueError("Initial capital must be positive.")

        if not Decimal("0") < self.risk_per_trade_percent <= Decimal("100"):
            raise ValueError("Risk per trade must be above 0 and at most 100.")

        if self.commission_percent < 0:
            raise ValueError("Commission cannot be negative.")

        if self.spread_bps < 0 or self.slippage_bps < 0:
            raise ValueError("Spread and slippage cannot be negative.")

        if self.maximum_open_positions < 1:
            raise ValueError("Maximum open positions must be at least 1.")

        if (
            not self.allow_overlapping_positions
            and self.maximum_open_positions != 1
        ):
            raise ValueError(
                "Multiple positions require allow_overlapping_positions=True."
            )


@dataclass(frozen=True)
class BacktestRequest:
    """Validated input for a backtest run."""

    data: AnalysisInput
    config: BacktestConfig = field(default_factory=BacktestConfig)
    start_index: int = 0
    end_index: int | None = None
    strategy_id: str = "default"

    def __post_init__(self) -> None:
        if self.start_index < 0:
            raise ValueError("Start index cannot be negative.")

        if self.end_index is not None:
            if self.end_index <= self.start_index:
                raise ValueError("End index must be greater than start index.")

            if self.end_index >= len(self.data.candles):
                raise ValueError("End index is outside the available dataset.")

        if not self.strategy_id.strip():
            raise ValueError("Strategy ID cannot be empty.")

        if self.start_index >= len(self.data.candles):
            raise ValueError("Start index is outside the available dataset.")


@dataclass(frozen=True)
class ExecutionCost:
    """Estimated costs applied to a simulated trade."""

    spread: Decimal = Decimal("0")
    slippage: Decimal = Decimal("0")
    commission: Decimal = Decimal("0")

    @property
    def total(self) -> Decimal:
        return self.spread + self.slippage + self.commission

    def __post_init__(self) -> None:
        if min(self.spread, self.slippage, self.commission) < 0:
            raise ValueError("Execution costs cannot be negative.")


@dataclass(frozen=True)
class SimulatedTrade:
    """One simulated historical trade."""

    trade_id: str
    symbol: str
    market: str
    timeframe: str
    direction: TradeDirection

    entry_time: datetime
    entry_price: Decimal
    quantity: Decimal
    stop_loss: Decimal
    take_profit: Decimal

    status: TradeStatus = "OPEN"
    exit_time: datetime | None = None
    exit_price: Decimal | None = None
    exit_reason: ExitReason | None = None

    gross_pnl: Decimal = Decimal("0")
    execution_cost: ExecutionCost = field(default_factory=ExecutionCost)
    net_pnl: Decimal = Decimal("0")
    risk_amount: Decimal = Decimal("0")
    r_multiple: Decimal | None = None

    def __post_init__(self) -> None:
        if not self.trade_id.strip():
            raise ValueError("Trade ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Trade symbol cannot be empty.")

        if not self.market.strip() or not self.timeframe.strip():
            raise ValueError("Market and timeframe cannot be empty.")

        if self.entry_time.tzinfo is None:
            raise ValueError("Entry time must be timezone-aware.")

        if self.entry_price <= 0 or self.quantity <= 0:
            raise ValueError("Entry price and quantity must be positive.")

        if self.stop_loss <= 0 or self.take_profit <= 0:
            raise ValueError("Stop loss and take profit must be positive.")

        if self.risk_amount < 0:
            raise ValueError("Risk amount cannot be negative.")

        if self.exit_time is not None and self.exit_time.tzinfo is None:
            raise ValueError("Exit time must be timezone-aware.")

        if self.exit_price is not None and self.exit_price <= 0:
            raise ValueError("Exit price must be positive.")

        if self.status == "CLOSED":
            if self.exit_time is None or self.exit_price is None:
                raise ValueError(
                    "Closed trades require exit time and exit price."
                )

            if self.exit_reason is None:
                raise ValueError("Closed trades require an exit reason.")

        if self.r_multiple is not None and self.risk_amount == 0:
            raise ValueError("R-multiple requires a positive risk amount.")


@dataclass(frozen=True)
class BacktestMetrics:
    """Performance statistics produced by a completed backtest."""

    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    breakeven_trades: int = 0

    gross_profit: Decimal = Decimal("0")
    gross_loss: Decimal = Decimal("0")
    total_costs: Decimal = Decimal("0")
    net_profit: Decimal = Decimal("0")

    win_rate_percent: Decimal = Decimal("0")
    profit_factor: Decimal | None = None
    expectancy_r: Decimal = Decimal("0")
    total_r: Decimal = Decimal("0")
    maximum_drawdown: Decimal = Decimal("0")
    maximum_drawdown_percent: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        counts = (
            self.total_trades,
            self.winning_trades,
            self.losing_trades,
            self.breakeven_trades,
        )

        if any(value < 0 for value in counts):
            raise ValueError("Trade counts cannot be negative.")

        if (
            self.winning_trades
            + self.losing_trades
            + self.breakeven_trades
            != self.total_trades
        ):
            raise ValueError("Trade outcome counts must equal total trades.")

        if not Decimal("0") <= self.win_rate_percent <= Decimal("100"):
            raise ValueError("Win rate must be between 0 and 100 percent.")

        if self.maximum_drawdown < 0 or self.maximum_drawdown_percent < 0:
            raise ValueError("Drawdown values cannot be negative.")

        if self.profit_factor is not None and self.profit_factor < 0:
            raise ValueError("Profit factor cannot be negative.")


@dataclass(frozen=True)
class BacktestResult:
    """Complete result of a historical backtest."""

    run_id: str
    strategy_id: str
    symbol: str
    market: str
    timeframe: str

    started_at: datetime
    completed_at: datetime

    initial_capital: Decimal
    final_equity: Decimal

    trades: tuple[SimulatedTrade, ...] = ()
    metrics: BacktestMetrics = field(default_factory=BacktestMetrics)
    warnings: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.run_id.strip() or not self.strategy_id.strip():
            raise ValueError("Run ID and strategy ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not self.market.strip() or not self.timeframe.strip():
            raise ValueError("Market and timeframe cannot be empty.")

        if self.started_at.tzinfo is None or self.completed_at.tzinfo is None:
            raise ValueError("Backtest timestamps must be timezone-aware.")

        if self.completed_at < self.started_at:
            raise ValueError("Completion time cannot precede start time.")

        if self.initial_capital <= 0:
            raise ValueError("Initial capital must be positive.")

        if self.final_equity < 0:
            raise ValueError("Final equity cannot be negative.")

        if self.metrics.total_trades != len(self.trades):
            raise ValueError("Metrics trade count must match trade records.")
