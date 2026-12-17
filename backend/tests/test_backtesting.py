
"""Unit tests for the UTIS historical backtesting engine."""

import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from app.analysis.models import AnalysisInput, OHLCV
from app.backtesting.engine import BacktestEngine
from app.backtesting.models import (
    BacktestConfig,
    BacktestRequest,
)


D = Decimal


def make_candle(
    timestamp: datetime,
    open_price: str = "100",
    high: str = "101",
    low: str = "99",
    close: str = "100",
) -> OHLCV:
    """Build a valid OHLCV candle for tests."""

    return OHLCV(
        timestamp=timestamp,
        open=D(open_price),
        high=D(high),
        low=D(low),
        close=D(close),
        volume=D("1000"),
    )


def make_analysis_input(
    candles: tuple[OHLCV, ...],
) -> AnalysisInput:
    """Build a minimal market analysis dataset."""

    return AnalysisInput(
        instrument_id="BTC-USD",
        symbol="BTC/USD",
        market="crypto",
        timeframe="1h",
        candles=candles,
    )


class BacktestEngineTests(unittest.TestCase):
    """Tests for historical backtest execution and reporting."""

    def setUp(self) -> None:
        self.start = datetime(
            2025, 1, 1, tzinfo=timezone.utc
        )

        self.data = make_analysis_input(
            (
                make_candle(
                    self.start,
                    open_price="100",
                    high="102",
                    low="98",
                    close="100",
                ),
                make_candle(
                    self.start + timedelta(hours=1),
                    open_price="100",
                    high="125",
                    low="99",
                    close="120",
                ),
            )
        )

    @staticmethod
    def buy_strategy(history: AnalysisInput):
        """Return a deterministic BUY signal for testing."""

        return SimpleNamespace(
            direction="BUY",
            stop_loss=D("90"),
            take_profit=D("120"),
        )

    @staticmethod
    def wait_strategy(history: AnalysisInput):
        """Return a non-trading signal."""

        return SimpleNamespace(
            direction="WAIT",
            stop_loss=None,
            take_profit=None,
        )

    def test_engine_returns_backtest_result(self) -> None:
        """A valid request should return a structured result."""

        engine = BacktestEngine(strategy=self.buy_strategy)

        request = BacktestRequest(
            data=self.data,
            strategy_id="test_strategy",
        )

        result = engine.run(request)

        self.assertEqual(result.strategy_id, "test_strategy")
        self.assertEqual(result.symbol, "BTC/USD")
        self.assertEqual(result.market, "crypto")
        self.assertEqual(result.timeframe, "1h")
        self.assertEqual(result.initial_capital, D("10000"))
        self.assertEqual(result.metrics.total_trades, 1)
        self.assertEqual(len(result.trades), 1)

    def test_buy_trade_exits_at_take_profit(self) -> None:
        """A candle reaching the target should close the trade."""

        engine = BacktestEngine(strategy=self.buy_strategy)

        result = engine.run(
            BacktestRequest(data=self.data)
        )

        trade = result.trades[0]

        self.assertEqual(trade.direction, "BUY")
        self.assertEqual(trade.status, "CLOSED")
        self.assertEqual(trade.entry_price, D("100"))
        self.assertEqual(trade.exit_price, D("120"))
        self.assertEqual(trade.exit_reason, "TAKE_PROFIT")
        self.assertGreater(trade.net_pnl, D("0"))

    def test_wait_signal_does_not_create_trade(self) -> None:
        """WAIT signals must not create simulated positions."""

        engine = BacktestEngine(strategy=self.wait_strategy)

        result = engine.run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertEqual(result.trades, ())
        self.assertEqual(result.final_equity, D("10000"))

    def test_invalid_trade_levels_are_skipped(self) -> None:
        """Invalid stop and target levels should be skipped."""

        def invalid_strategy(history: AnalysisInput):
            return SimpleNamespace(
                direction="BUY",
                stop_loss=D("105"),
                take_profit=D("110"),
            )

        engine = BacktestEngine(strategy=invalid_strategy)

        result = engine.run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertTrue(result.warnings)

    def test_execution_costs_reduce_net_profit(self) -> None:
        """Commission should reduce simulated net profit."""

        no_cost_engine = BacktestEngine(
            strategy=self.buy_strategy
        )

        cost_engine = BacktestEngine(
            strategy=self.buy_strategy
        )

        no_cost_result = no_cost_engine.run(
            BacktestRequest(
                data=self.data,
                config=BacktestConfig(
                    commission_percent=D("0")
                ),
            )
        )

        cost_result = cost_engine.run(
            BacktestRequest(
                data=self.data,
                config=BacktestConfig(
                    commission_percent=D("0.1")
                ),
            )
        )

        self.assertGreater(
            no_cost_result.metrics.net_profit,
            cost_result.metrics.net_profit,
        )

    def test_invalid_start_index_is_rejected(self) -> None:
        """A start index outside the dataset must be rejected."""

        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                start_index=len(self.data.candles),
            )

    def test_invalid_strategy_id_is_rejected(self) -> None:
        """A blank strategy identifier must be rejected."""

        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                strategy_id=" ",
            )


if __name__ == "__main__":
    unittest.main()
