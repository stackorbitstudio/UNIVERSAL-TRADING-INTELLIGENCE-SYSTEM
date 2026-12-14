import importlib
import inspect
import pathlib
import random
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

from app.analysis.indicators.base import TechnicalIndicator
from app.analysis.models import OHLCV, AnalysisInput
from app.signals.backtest import run_backtest
from app.signals.risk import position_size
from app.strategies.trend_pullback import evaluate

ROOT = pathlib.Path(__file__).resolve().parents[1]


def candles(count=600, seed=7):
    rng, price, out = random.Random(seed), D("100"), []
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    for i in range(count):
        vol = 0.06 if (i // 25) % 6 == 5 else 0.008
        opening = price
        price = max(D("1"), (price * D(str(round(1 + rng.gauss(0, vol), 6)))).quantize(D("0.0001")))
        out.append(OHLCV(start + timedelta(hours=i), opening, max(opening, price) * D("1.004"),
                         min(opening, price) * D("0.996"), price, D(1000 + i % 97)))
    return tuple(out)


def dataset(rows):
    return AnalysisInput("x", "BTC/USDT", "crypto", "1h", tuple(rows))


def indicator_classes():
    for path in sorted((ROOT / "app/analysis/indicators").glob("*.py")):
        module = importlib.import_module(f"app.analysis.indicators.{path.stem}")
        for name, cls in vars(module).items():
            if (inspect.isclass(cls) and cls.__module__ == module.__name__
                    and issubclass(cls, TechnicalIndicator) and not inspect.isabstract(cls)):
                yield cls


class IndicatorTests(unittest.TestCase):
    def test_all_indicators_run_without_lookahead(self):
        rows = candles()
        cut = 400
        changed = rows[:cut] + tuple(
            OHLCV(c.timestamp, c.open * 3, c.high * 3, c.low * 3, c.close * 3, c.volume * 5)
            if n % 2 else c for n, c in enumerate(rows[cut:]))
        limit = rows[cut - 1].timestamp
        for cls in indicator_classes():
            with self.subTest(cls.__name__):
                before = [(v.name, v.timestamp, v.value)
                          for v in cls().calculate(dataset(rows)) if v.timestamp <= limit]
                after = [(v.name, v.timestamp, v.value)
                         for v in cls().calculate(dataset(changed)) if v.timestamp <= limit]
                self.assertEqual(before, after)


class SignalTests(unittest.TestCase):
    def test_risk_is_one_percent(self):
        self.assertEqual(position_size(D("1000"), D("100"), D("95")), D("2"))

    def test_position_capped_at_capital(self):
        self.assertEqual(position_size(D("1000"), D("100"), D("99.9")), D("10"))

    def test_short_history_is_no_trade(self):
        self.assertEqual(evaluate(dataset(candles(10))).direction, "NO_TRADE")

    def test_signal_levels_are_ordered(self):
        rows = candles()
        for end in range(60, len(rows)):
            s = evaluate(dataset(rows[:end]))
            if s.direction == "BUY":
                self.assertTrue(s.stop_loss < s.entry < s.take_profit)
            if s.direction == "SELL":
                self.assertTrue(s.take_profit < s.entry < s.stop_loss)

    def test_backtest_runs(self):
        report = run_backtest(dataset(candles()))
        self.assertGreater(report.trades, 0)
        self.assertLessEqual(report.wins, report.trades)


if __name__ == "__main__":
    unittest.main()
