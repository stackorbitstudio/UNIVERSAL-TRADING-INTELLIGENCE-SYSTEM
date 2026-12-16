
# UTIS — Phase 4: Strategy Library

## 1. Overview

Phase 4 introduces the Universal Trading Intelligence System (UTIS)
strategy library.

The library contains independent trading strategy modules for
Crypto and Forex market analysis.

The strategies generate analytical signals only.

They do not execute trades or place orders.

## 2. Implemented Strategy Modules

The following eight strategy modules are registered:

| Strategy ID | Strategy Module |
|---|---|
| trend_following | Trend Following |
| momentum | Momentum |
| price_action | Price Action |
| mean_reversion | Mean Reversion |
| market_structure | Market Structure |
| liquidity | Liquidity |
| volume | Volume |
| quantitative | Quantitative |

## 3. Core Architecture

The strategy library is organized into these components:

- `models.py` — StrategyConfig and StrategySignal data models.
- `base.py` — Common abstract strategy interface.
- `trend_following.py` — Trend direction analysis.
- `momentum.py` — Price momentum analysis.
- `price_action.py` — Candle breakout analysis.
- `mean_reversion.py` — Deviation from rolling mean.
- `market_structure.py` — Basic higher-high and lower-low analysis.
- `liquidity.py` — Potential liquidity sweep detection.
- `volume.py` — Volume expansion analysis.
- `quantitative.py` — Statistical return deviation analysis.
- `registry.py` — Strategy registration and lookup.
- `engine.py` — Central strategy evaluation engine.
- `__init__.py` — Public package exports.

## 4. Signal Directions

Strategies can return four signal directions:

- `BUY`
- `SELL`
- `WAIT`
- `NO_TRADE`

Every strategy signal includes:

- Strategy ID
- Trading symbol
- Market
- Timeframe
- Direction
- Reason
- Confidence
- Optional entry price
- Optional stop-loss
- Optional take-profit
- Additional metadata

Stop-loss and take-profit calculations are not fully implemented
in this phase. They must be handled and validated by the risk
management phase.

## 5. Strategy Configuration

The common configuration model currently supports:

- Lookback period
- Reward-to-risk setting
- Minimum confidence setting

Some configuration fields are not yet consumed by every strategy.
Their consistent application will be handled during later
integration and risk-management work.

## 6. Strategy Engine

The `StrategyEngine`:

1. Loads the registered strategies.
2. Accepts market candles and instrument information.
3. Applies strategy-specific configurations.
4. Evaluates each registered strategy independently.
5. Collects the resulting StrategySignal objects.
6. Returns the complete list of strategy results.

The engine does not execute trades.

Input candle validation and market-data quality checks must be
performed by the relevant data and analysis validation layers.

## 7. Automated Tests

The test file is:

`backend/tests/test_strategy_library.py`

It covers:

- Strategy registration
- Unique strategy IDs
- Base strategy inheritance
- Strategy lookup
- Engine registration count
- Multi-strategy evaluation
- Signal output structure
- Empty candle rejection
- Missing market information
- Invalid configuration rejection
- Valid configuration acceptance
- Insufficient candle history

Run the tests from the repository root:

```bash
cd backend
python -m pytest tests/test_strategy_library.py -v
```

The tests must be executed in the project environment before
Phase 4 is considered verified.

## 8. Important Limitations

The current strategies are foundational analytical implementations.

They are not yet validated trading systems.

Before real-world use, they require:

- Formula and logic review
- Historical data testing
- Out-of-sample validation
- Walk-forward testing
- Spread, fee and slippage modeling
- Forex-specific market-session handling
- Crypto exchange-specific validation
- Strategy performance measurement
- Risk-management integration
- Paper-trading evaluation

A BUY or SELL signal is not a guarantee of profit.

## 9. Integration Roadmap

Phase 4 will connect with:

- Phase 2 — Market Data Infrastructure
- Phase 3 — Analysis and Indicators
- Phase 5 — Decision and Risk Management
- Phase 6 — Backtesting and Signal Management

The next phase will introduce centralized decision-making,
signal scoring and risk validation.

## 10. Phase Status

Phase 4 implementation files:

- [x] Strategy models
- [x] Base strategy interface
- [x] Trend following strategy
- [x] Momentum strategy
- [x] Price action strategy
- [x] Mean reversion strategy
- [x] Market structure strategy
- [x] Liquidity strategy
- [x] Volume strategy
- [x] Quantitative strategy
- [x] Strategy registry
- [x] Strategy engine
- [x] Package exports
- [x] Automated test file
- [x] Phase documentation

**Implementation files delivered: 15 of 15.**

This does not mean the complete UTIS platform is production-ready.
Integration, test execution, strategy validation and later phases
remain necessary. 
