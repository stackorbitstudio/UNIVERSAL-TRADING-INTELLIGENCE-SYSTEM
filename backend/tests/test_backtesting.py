
"""Unit tests for the UTIS historical backtesting engine."""

import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from app.analysis.models import AnalysisInput, OHLCV
from app.backtesting.engine import BacktestEngine
from app.backtesting.models import BacktestConfig, BacktestRequest


D = Decimal


def make_candle(
    timestamp: datetime,
    open_price: str = "100",
    high: str = "101",
    low: str = "99",
    close: str = "100",
) -> OHLCV:
    """Build a valid historical OHLCV candle."""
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
    """Build a valid analysis dataset."""
    return AnalysisInput(
        instrument_id="BTC-USD",
        symbol="BTC/USD",
        market="crypto",
        timeframe="1h",
        candles=candles,
    )


def make_signal(
    direction: str = "BUY",
    stop_loss: str | None = "90",
    take_profit: str | None = "120",
):
    """Create a deterministic strategy signal."""
    return SimpleNamespace(
        direction=direction,
        stop_loss=D(stop_loss) if stop_loss is not None else None,
        take_profit=(
            D(take_profit) if take_profit is not None else None
        ),
    )


class BacktestEngineTests(unittest.TestCase):
    """Tests for historical simulation and reporting."""

    def setUp(self) -> None:
        self.start = datetime(2025, 1, 1, tzinfo=timezone.utc)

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
        """Return a deterministic BUY signal."""
        return make_signal("BUY", "90", "120")

    @staticmethod
    def wait_strategy(history: AnalysisInput):
        """Return a non-trading signal."""
        return make_signal("WAIT", None, None)

    @staticmethod
    def one_signal_strategy(history: AnalysisInput):
        """Signal only on the first evaluated candle."""
        if len(history.candles) == 1:
            return make_signal("BUY", "90", "120")
        return make_signal("WAIT", None, None)

    def test_engine_returns_structured_backtest_result(self) -> None:
        engine = BacktestEngine(strategy=self.buy_strategy)

        result = engine.run(
            BacktestRequest(
                data=self.data,
                strategy_id="test_strategy",
            )
        )

        self.assertEqual(result.strategy_id, "test_strategy")
        self.assertEqual(result.symbol, "BTC/USD")
        self.assertEqual(result.market, "crypto")
        self.assertEqual(result.timeframe, "1h")
        self.assertEqual(result.initial_capital, D("10000"))
        self.assertEqual(result.metrics.total_trades, 1)
        self.assertEqual(len(result.trades), 1)
        self.assertTrue(result.run_id)
        self.assertLessEqual(result.started_at, result.completed_at)

    def test_buy_trade_exits_at_take_profit(self) -> None:
        engine = BacktestEngine(strategy=self.buy_strategy)

        result = engine.run(BacktestRequest(data=self.data))
        trade = result.trades[0]

        self.assertEqual(trade.direction, "BUY")
        self.assertEqual(trade.status, "CLOSED")
        self.assertEqual(trade.entry_price, D("100"))
        self.assertEqual(trade.exit_price, D("120"))
        self.assertEqual(trade.exit_reason, "TAKE_PROFIT")
        self.assertGreater(trade.net_pnl, D("0"))

    def test_sell_trade_exits_at_take_profit(self) -> None:
        candles = (
            make_candle(self.start),
            make_candle(
                self.start + timedelta(hours=1),
                open_price="100",
                high="101",
                low="89",
                close="92",
            ),
        )
        data = make_analysis_input(candles)

        def sell_strategy(history):
            return make_signal("SELL", "110", "90")

        result = BacktestEngine(strategy=sell_strategy).run(
            BacktestRequest(data=data)
        )

        trade = result.trades[0]

        self.assertEqual(trade.direction, "SELL")
        self.assertEqual(trade.exit_price, D("90"))
        self.assertEqual(trade.exit_reason, "TAKE_PROFIT")
        self.assertGreater(trade.net_pnl, D("0"))

    def test_buy_stop_loss_is_used_when_stop_and_target_both_hit(self):
        candles = (
            make_candle(self.start),
            make_candle(
                self.start + timedelta(hours=1),
                open_price="100",
                high="121",
                low="89",
                close="110",
            ),
        )
        data = make_analysis_input(candles)

        result = BacktestEngine(strategy=self.buy_strategy).run(
            BacktestRequest(data=data)
        )

        trade = result.trades[0]

        self.assertEqual(trade.exit_reason, "STOP_LOSS")
        self.assertEqual(trade.exit_price, D("90"))
        self.assertLess(trade.net_pnl, D("0"))

    def test_wait_signal_does_not_create_trade(self) -> None:
        result = BacktestEngine(strategy=self.wait_strategy).run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertEqual(result.trades, ())
        self.assertEqual(result.final_equity, D("10000"))
        self.assertEqual(result.metrics.net_profit, D("0"))

    def test_strategy_receives_only_closed_candle_history(self) -> None:
        observed_history_lengths = []

        def recording_strategy(history):
            observed_history_lengths.append(len(history.candles))
            return self.wait_strategy(history)

        BacktestEngine(strategy=recording_strategy).run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(observed_history_lengths, [1])

    def test_entry_uses_next_candle_open(self) -> None:
        candles = (
            make_candle(self.start, close="100"),
            make_candle(
                self.start + timedelta(hours=1),
                open_price="105",
                high="125",
                low="104",
                close="120",
            ),
        )
        data = make_analysis_input(candles)

        result = BacktestEngine(strategy=self.buy_strategy).run(
            BacktestRequest(data=data)
        )

        self.assertEqual(result.trades[0].entry_price, D("105"))

    def test_risk_based_position_size_is_calculated(self) -> None:
        result = BacktestEngine(strategy=self.buy_strategy).run(
            BacktestRequest(data=self.data)
        )

        trade = result.trades[0]

        # 1% of 10,000 = 100 risk budget.
        # Entry 100 minus stop 90 = 10 price risk.
        # Quantity = 100 / 10 = 10.
        self.assertEqual(trade.quantity, D("10"))
        self.assertEqual(trade.risk_amount, D("100"))

    def test_execution_costs_reduce_net_profit(self) -> None:
        no_cost_result = BacktestEngine(
            strategy=self.buy_strategy
        ).run(
            BacktestRequest(
                data=self.data,
                config=BacktestConfig(
                    commission_percent=D("0"),
                ),
            )
        )

        cost_result = BacktestEngine(
            strategy=self.buy_strategy
        ).run(
            BacktestRequest(
                data=self.data,
                config=BacktestConfig(
                    commission_percent=D("0.1"),
                ),
            )
        )

        self.assertGreater(
            no_cost_result.metrics.net_profit,
            cost_result.metrics.net_profit,
        )
        self.assertGreater(
            cost_result.metrics.total_costs,
            D("0"),
        )

    def test_invalid_trade_levels_are_skipped(self) -> None:
        def invalid_strategy(history):
            return make_signal("BUY", "105", "110")

        result = BacktestEngine(strategy=invalid_strategy).run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertTrue(result.warnings)

    def test_missing_stop_loss_or_take_profit_is_skipped(self) -> None:
        def incomplete_strategy(history):
            return make_signal("BUY", None, "120")

        result = BacktestEngine(strategy=incomplete_strategy).run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertTrue(result.warnings)

    def test_unknown_signal_direction_does_not_create_trade(self) -> None:
        def invalid_direction_strategy(history):
            return make_signal("HOLD", "90", "120")

        result = BacktestEngine(
            strategy=invalid_direction_strategy
        ).run(
            BacktestRequest(data=self.data)
        )

        self.assertEqual(result.metrics.total_trades, 0)
        self.assertEqual(result.trades, ())

    def test_trade_closes_at_end_of_available_data(self) -> None:
        candles = (
            make_candle(self.start),
            make_candle(
                self.start + timedelta(hours=1),
                open_price="100",
                high="105",
                low="95",
                close="102",
            ),
            make_candle(
                self.start + timedelta(hours=2),
                open_price="102",
                high="108",
                low="101",
                close="106",
            ),
        )
        data = make_analysis_input(candles)

        result = BacktestEngine(
            strategy=self.one_signal_strategy
        ).run(
            BacktestRequest(data=data)
        )

        trade = result.trades[0]

        self.assertEqual(trade.exit_reason, "END_OF_DATA")
        self.assertEqual(trade.exit_price, D("106"))
        self.assertEqual(
            trade.exit_time,
            candles[-1].timestamp,
        )

    def test_start_and_end_indices_limit_signal_evaluation(self) -> None:
        candles = (
            make_candle(self.start),
            make_candle(self.start + timedelta(hours=1)),
            make_candle(
                self.start + timedelta(hours=2),
                open_price="100",
                high="125",
                low="99",
                close="120",
            ),
            make_candle(self.start + timedelta(hours=3)),
        )
        data = make_analysis_input(candles)
        observed_lengths = []

        def recording_strategy(history):
            observed_lengths.append(len(history.candles))
            return make_signal("WAIT", None, None)

        BacktestEngine(strategy=recording_strategy).run(
            BacktestRequest(
                data=data,
                start_index=1,
                end_index=2,
            )
        )

        self.assertEqual(observed_lengths, [2])

    def test_invalid_start_index_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                start_index=len(self.data.candles),
            )

    def test_negative_start_index_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                start_index=-1,
            )

    def test_invalid_end_index_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                start_index=1,
                end_index=1,
            )

    def test_end_index_outside_dataset_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                end_index=len(self.data.candles),
            )

    def test_invalid_strategy_id_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BacktestRequest(
                data=self.data,
                strategy_id=" ",
            )


if __name__ == "__main__":
    unittest.main()
    
