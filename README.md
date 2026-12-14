Universal Trading Intelligence System (UTIS)

A cloud-based, multi-market trading intelligence platform for Cryptocurrency and Forex. UTIS is designed to collect market data, analyze market conditions, evaluate independent trading strategies, manage risk, and generate structured trading signals.

Project Vision

The goal of UTIS is to build a professional trading intelligence system capable of:

- Collecting historical and live market data.
- Analyzing market trends, momentum, volatility, volume, and price action.
- Evaluating multiple independent trading strategies.
- Combining analytical results into structured decisions.
- Applying risk management before publishing signals.
- Tracking signal performance and historical results.
- Providing a public market analysis dashboard.

Supported Markets

- Cryptocurrency
- Forex

Signal Directions

- BUY
- SELL
- WAIT
- NO_TRADE

Signals are analytical outputs. They are not guaranteed trading results.

Core System Modules

1. Market Data Infrastructure

- Exchange and market data providers.
- Live ticker collection.
- Historical candle collection.
- Data normalization.
- Data validation and quality checks.
- Provider health monitoring.
- Rate limiting.
- Caching.
- Historical backfilling.
- Missing candle detection and repair.
- Dataset preparation and chronological splitting.

2. Analysis Infrastructure

- OHLCV data conversion and validation.
- Technical indicator calculation engine.
- Trend indicators.
- Momentum indicators.
- Volume indicators.
- Volatility indicators.
- Market structure analysis.
- Support and resistance analysis.
- Fibonacci analysis.
- Liquidity sweep detection.
- Fair Value Gap detection.
- Order block detection.
- Candle and price movement analysis.
- Statistical return analysis.
- Drawdown and performance measurements.
- Volatility shock and cluster analysis.

3. Strategy Library

Planned independent strategy families:

- Trend Following
- Momentum Trading
- Price Action
- Mean Reversion
- Market Structure
- Liquidity Analysis
- Volume Analysis
- Advanced Quantitative Strategies

4. Intelligence and Risk Engine

- Multi-strategy evaluation.
- Signal scoring.
- Decision validation.
- Entry and exit analysis.
- Stop-loss and take-profit calculations.
- Risk-to-reward evaluation.
- Volatility-based risk controls.
- Exposure and correlation checks.
- Signal expiry and invalidation.

5. Backtesting and Signal Management

- Historical strategy backtesting.
- Out-of-sample testing.
- Walk-forward validation.
- Paper trading.
- Signal history.
- Signal lifecycle management.
- Performance reporting.
- Drawdown and risk statistics.

6. Public Dashboard

- Market overview.
- Cryptocurrency and Forex markets.
- Published trading signals.
- Signal history.
- Market analysis.
- Performance statistics.
- Responsive website interface.

Technology Stack

Frontend

- Next.js
- React
- TypeScript

Backend

- Python
- FastAPI

Database and Infrastructure

- PostgreSQL
- Redis
- Docker
- Docker Compose
- GitHub Actions

System Architecture

The public website provides access to published market analysis and signals.

The private backend handles market data collection, analysis, strategy execution, risk validation, and signal management.

Database credentials, API keys, strategy configurations, and administrative operations must remain protected.

The initial system is read-only regarding external trading accounts. It does not execute real-money trades.

Development Roadmap

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Intelligence and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Professional Testing and Production Deployment

Current Development Status

Current Phase: Phase 3 — Analysis Infrastructure

Implementation work has progressed through 400 numbered development steps.

The current focus is expanding the analysis and indicator library.

The project is still under development. Numbered implementation steps do not represent completed production testing or deployment.

Getting Started

Requirements

- Python 3.12+
- Node.js 20+
- Docker
- Docker Compose

Start Development Environment

docker compose up --build

Local Services

Frontend:

http://localhost:3000

Backend API:

http://localhost:8000

Backend Health Check:

http://localhost:8000/api/v1/health

API Documentation:

http://localhost:8000/docs

Security

- Never commit API keys or passwords.
- Use environment variables for sensitive configuration.
- Keep backend and database access protected.
- Apply authentication and authorization to private operations.
- Validate incoming market data.
- Use secure production deployment settings.

Important Notice

UTIS is a trading research and educational software project.

Generated signals are analytical outputs, not guarantees of future market performance.

Backtesting results do not guarantee future profitability.

No automatic real-money trade execution is enabled in the initial system.

## Local Signals (works without Docker)

Signal, position size, and backtest from your own CSV of closed candles
(header: `timestamp,open,high,low,close,volume`):

```bash
cd backend
python -m app.signals.cli data.csv BTC/USDT 4h --capital 1000
```

Run the tests:

```bash
cd backend
python -m unittest discover -s tests -t .
```

The trend pullback strategy is an example and has not been proven profitable.
The backtest includes a flat 0.1% round-trip cost and ignores funding and swap.

## Website Signals

`frontend/app/components/LiveSignals.tsx` shows BTC and ETH signals from closed
4h Binance candles. It runs in the browser and does not need the backend.
Pushing to `main` publishes the website through GitHub Pages (`deploy.yml`).
