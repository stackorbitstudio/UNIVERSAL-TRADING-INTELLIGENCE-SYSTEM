"""Signal and backtest from a CSV file.

CSV header: timestamp,open,high,low,close,volume  (ISO 8601, closed candles only)
Usage: python -m app.signals.cli data.csv BTC/USDT 4h --capital 1000
"""

import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal

from app.analysis.models import OHLCV, AnalysisInput
from app.signals.backtest import run_backtest
from app.signals.risk import position_size
from app.strategies.trend_pullback import evaluate


def load_csv(path: str) -> tuple[OHLCV, ...]:
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = []
        for row in csv.DictReader(handle):
            when = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            rows.append(OHLCV(when, *(Decimal(row[k]) for k in
                              ("open", "high", "low", "close", "volume"))))
    return tuple(sorted(rows, key=lambda c: c.timestamp))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file")
    parser.add_argument("symbol")
    parser.add_argument("timeframe")
    parser.add_argument("--capital", type=Decimal, default=Decimal("1000"))
    args = parser.parse_args()

    data = AnalysisInput(args.symbol, args.symbol, "crypto", args.timeframe,
                         load_csv(args.csv_file))
    signal = evaluate(data)
    print(f"Last candle: {data.candles[-1].timestamp.isoformat()}")
    print(f"Signal: {signal.direction} ({signal.reason})")
    if signal.entry is not None:
        size = position_size(args.capital, signal.entry, signal.stop_loss)
        print(f"Entry {signal.entry}  Stop {signal.stop_loss}  Target {signal.take_profit:.4f}")
        print(f"Quantity {size:.6f}")

    report = run_backtest(data)
    print(f"Backtest: {report.trades} trades, {report.wins} wins, "
          f"expectancy {report.expectancy_r:.2f}R, total {report.total_r:.2f}R, "
          f"max drawdown {report.max_drawdown_r:.2f}R")


if __name__ == "__main__":
    main()
