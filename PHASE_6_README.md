
# UTIS — Phase 6: Backtesting & Signal Management

## 1. Overview

Phase 6 introduces historical strategy backtesting and signal lifecycle
management for the Universal Trading Intelligence System (UTIS).

The purpose of this phase is to evaluate strategy signals against historical
market data and manage informational trading signals throughout their
lifecycle.

**Important:** UTIS is a signal and research platform. Backtesting and
signal management do not execute live trades or guarantee future profits.

## 2. Phase 6 Objectives

- Run strategies against historical OHLCV market data.
- Simulate trade entries and exits.
- Simulate stop-loss and take-profit outcomes.
- Estimate spread, slippage, and commission.
- Calculate gross and net profit and loss.
- Calculate R-multiples and performance metrics.
- Track equity and drawdown.
- Validate historical data and backtest ranges.
- Support out-of-sample testing.
- Support walk-forward testing.
- Create and manage informational trading signals.
- Record signal lifecycle events.

## 3. Backtesting Engine

Location:

`backend/app/backtesting/`

| File | Responsibility |
|---|---|
| `__init__.py` | Backtesting package |
| `models.py` | Configuration, requests, trades and results |
| `costs.py` | Spread, slippage and commission estimates |
| `execution.py` | Simulated trade execution and exits |
| `engine.py` | Historical backtesting orchestration |
| `metrics.py` | Performance calculations |
| `equity.py` | Equity and drawdown calculations |
| `validation.py` | Historical data validation |
| `out_of_sample.py` | Out-of-sample testing support |
| `walk_forward.py` | Walk-forward testing support |

### Backtest Configuration

The backtesting configuration supports:

- Initial capital
- Risk per trade percentage
- Commission percentage
- Spread in basis points
- Slippage in basis points
- Maximum open positions
- Overlapping-position configuration

Monetary calculations use Python Decimal values to reduce floating-point
rounding errors.

### Simulated Trade Lifecycle

A simulated trade can contain:

- Trade identifier
- Symbol and market
- Direction
- Entry timestamp and price
- Quantity
- Stop-loss and take-profit levels
- Exit timestamp and price
- Exit reason
- Gross P/L
- Execution costs
- Net P/L
- R-multiple

Supported exit reasons include:

- STOP_LOSS
- TAKE_PROFIT
- END_OF_DATA
- SIGNAL_INVALIDATED

## 4. Execution Cost Model

The cost module estimates:

### Spread

Estimated from price, quantity and spread basis points.

### Slippage

Estimated from price, quantity and slippage basis points.

### Commission

Estimated as a percentage of execution notional value.

### Round-trip costs

Entry and exit costs are calculated separately and combined.

These are estimates. Actual broker and exchange costs can differ.

## 5. Performance Metrics

The backtesting result models support:

- Total trades
- Winning trades
- Losing trades
- Breakeven trades
- Gross profit
- Gross loss
- Total execution costs
- Net profit
- Win rate
- Profit factor
- Expectancy in R
- Total R
- Maximum drawdown
- Maximum drawdown percentage

A high win rate alone does not establish that a strategy is profitable.
Costs, drawdown, expectancy and out-of-sample performance also matter.

## 6. Historical Validation

Historical testing must avoid:

- Look-ahead bias
- Future candle leakage
- Invalid timestamps
- Duplicate or unordered candles
- Incorrect test boundaries
- Unrealistic execution assumptions

Out-of-sample and walk-forward testing help evaluate whether strategy
performance remains consistent outside the data used for development.

They do not eliminate overfitting or guarantee future performance.

## 7. Signal Management

Location:

`backend/app/signals/`

| File | Responsibility |
|---|---|
| `models.py` | Signal records, events and collections |
| `manager.py` | Signal creation, registration, retrieval and filtering |
| `lifecycle.py` | Signal closing, expiry and invalidation |
| `backtest.py` | Backtesting integration with signal-related workflows |

### Supported Signal Directions

- BUY
- SELL
- WAIT
- NO_TRADE

BUY and SELL signals require valid entry, stop-loss and take-profit levels.

WAIT and NO_TRADE signals do not contain trade levels.

### Signal Statuses

- ACTIVE
- CLOSED
- EXPIRED
- INVALIDATED
- REJECTED

### Signal Audit Events

The signal models support immutable event records for:

- CREATED
- UPDATED
- CLOSED
- EXPIRED
- INVALIDATED
- REJECTED

The current SignalManager implementation uses in-memory,
process-local storage. It is not persistent database storage.

## 8. Automated Tests

Phase 6 test files:

`backend/tests/test_backtesting.py`

`backend/tests/test_backtesting_costs.py`

`backend/tests/test_signal_management.py`

Run the tests from the backend directory:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Run individual test modules:

```bash
python -m unittest tests.test_backtesting -v
python -m unittest tests.test_backtesting_costs -v
python -m unittest tests.test_signal_management -v
```

The commands describe the intended test procedure. Test success must be
confirmed from actual execution or CI results.

## 9. Important Limitations

Phase 6 does not by itself establish production readiness.

Before relying on backtest results, the following must be reviewed:

1. Entry and exit execution assumptions.
2. Stop-loss and take-profit behavior when both levels are reached in one
   candle.
3. Overlapping-position and maximum-position enforcement.
4. Spread, slippage and commission assumptions.
5. Position sizing and equity accounting.
6. Out-of-sample and walk-forward boundary handling.
7. Look-ahead bias and historical data integrity.
8. Integration with persistent signal storage.
9. Concurrency and lifecycle transition safety.
10. Automated test and CI results.

The current signal manager is in-memory and process-local. Persistent
storage, production deployment, monitoring and security controls require
additional implementation and validation.

## 10. Safety and Trading Disclaimer

UTIS provides informational trading signals and historical research tools.

- It does not submit live exchange orders.
- Backtest results are historical simulations.
- Simulated costs may differ from actual trading costs.
- Historical performance does not guarantee future results.
- Strategies require independent validation before real-world use.

## 11. Phase 6 Completion Checklist

- [ ] Backtesting engine files committed.
- [ ] Signal management files committed.
- [ ] Backtesting tests committed.
- [ ] Cost calculation tests committed.
- [ ] Signal management tests committed.
- [ ] Phase 6 documentation committed.
- [ ] All Phase 6 tests executed successfully.
- [ ] CI workflows reviewed.
- [ ] Backtesting integration reviewed.
- [ ] Known limitations documented and addressed where required.

## 12. Next Phase

After Phase 6 implementation and verification, proceed to:

**Phase 7 — Public Website & Dashboard**

The public interface will present validated informational signals,
market analysis, strategy information and backtesting reports.

Production readiness must be assessed separately before public reliance
on trading performance or signal claims.
