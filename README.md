Universal Trading Intelligence System (UTIS)

A Multi-Market Trading Intelligence and Analysis Platform

UTIS is a cloud-oriented trading intelligence and market-analysis platform designed for cryptocurrency and Forex markets.

Its purpose is to collect and validate market data, analyze market conditions, evaluate UTIS strategies, assess risk, and generate structured informational trading signals.

«Important: UTIS is a signal-only platform. It does not automatically execute real-money trades or place orders through exchanges or brokers.»

---

1. Project Vision

UTIS aims to provide a professional-grade trading intelligence platform with:

- Cryptocurrency and Forex market analysis.
- Live and historical market-data collection.
- Technical indicators and quantitative analysis.
- Multiple independent trading strategies.
- BUY, SELL, WAIT, and NO TRADE decisions.
- Risk assessment and signal validation.
- Historical backtesting and performance analysis.
- Signal history and lifecycle tracking.
- A responsive public dashboard.

UTIS supports research and informed decision-making. It does not guarantee profitable trading results.

2. Supported Markets

Cryptocurrency

The platform includes development for:

- Live market prices and ticker data.
- Historical OHLCV candles.
- Trading volume and market statistics.
- Technical analysis and indicators.
- Market screening.
- UTIS-generated trading signals.

Current limitations:

- The frontend still has a limited hard-coded list of crypto pairs.
- Full exchange instrument discovery remains pending.
- End-to-end live signal integration requires further verification.

Forex

The platform is designed to support:

- Currency pairs.
- Exchange rates.
- Historical OHLCV data.
- Technical analysis.
- Market indicators.
- Informational trading signals.

Current limitation: Reliable live Forex OHLCV provider integration is incomplete. Forex must not be described as fully operational until its provider, data format, refresh policy, and backend integration have been verified.

3. Signal Architecture

UTIS uses its own strategy engine to evaluate market data.

Locked LiveSignals Architecture

1. Binance provides raw cryptocurrency market data only: prices, OHLCV candles, and volume.
2. UTIS analysis components calculate trend, momentum, RSI, ATR, and market structure information.
3. UTIS "StrategyEngine" evaluates registered strategies.
4. UTIS generates BUY, SELL, WAIT, or NO TRADE decisions.
5. Entry, Stop Loss, Take Profit, confidence, and risk/reward are determined by UTIS components where supported.

Strict provider restriction:

- Binance trading signals and recommendations must never be consumed.
- Third-party signal recommendations must never be presented as UTIS signals.
- Binance is a raw market-data source, not the signal decision engine.
- No valid UTIS result means the platform must show No UTIS Signal Yet.
- Signals must never be fabricated.
- Real-money order execution is outside the platform's approved scope.

Signal Types

Signal| Meaning
BUY| Potential bullish opportunity
SELL| Potential bearish opportunity
WAIT| Wait for further confirmation
NO TRADE| No valid opportunity under current rules

Signals are analytical outputs, not guaranteed trading instructions or executed orders.

Backend Signal Endpoints

Endpoint| Purpose
"GET /api/v1/signals/strategies"| Lists registered UTIS strategies
"GET /api/v1/signals/generate"| Evaluates supplied OHLCV data using UTIS strategies
"GET /api/v1/signals/live"| Collects Binance raw crypto candles and evaluates them through UTIS

The live endpoint:

- Supports registered active Binance crypto instruments.
- Uses the application-managed Binance provider.
- Restricts collection to Binance raw market data.
- Excludes incomplete candles from analysis.
- Uses the existing UTIS StrategyEngine.
- Returns an explicit no-signal response when valid results are unavailable.

The Forex live-signal workflow remains a separate integration task.

4. Core Capabilities

4.1 Market Data Infrastructure

Development includes:

- Market-data provider modules.
- Live ticker collection.
- Historical candle collection.
- OHLCV normalization.
- Data validation.
- Missing and duplicate candle checks.
- Provider health handling.
- Rate-limit handling.
- Caching and dataset preparation.

Remaining work includes complete provider registration, Forex integration, full instrument discovery, and end-to-end data verification.

4.2 Analysis Infrastructure

The repository contains analysis and indicator modules covering:

- Moving averages.
- Trend indicators.
- Momentum indicators.
- Volatility indicators.
- Volume analysis.
- Market structure.
- Support and resistance.
- Fibonacci analysis.
- Liquidity sweep detection.
- Fair Value Gap analysis.
- Order block analysis.
- Price action analysis.
- Statistical return analysis.
- Drawdown and risk statistics.

The existence of an indicator module does not independently prove that every formula, edge case, or live-data integration has been validated.

4.3 Strategy Library

Eight strategy families are represented:

1. Trend Following
2. Momentum
3. Price Action
4. Mean Reversion
5. Market Structure
6. Liquidity Analysis
7. Volume Analysis
8. Quantitative Strategies

All strategy outputs must originate from UTIS strategy logic. Strategy performance requires historical, out-of-sample, and market-specific validation.

4.4 Intelligence and Risk Management

Development components cover:

- Multi-strategy evaluation.
- Signal scoring.
- Decision validation.
- Entry analysis.
- ATR-based stop-loss calculations.
- Take-profit calculations.
- Risk-to-reward evaluation.
- Position sizing.
- Exposure and correlation analysis.
- Drawdown and volatility measurements.
- Liquidity and transaction-cost assessment.
- Signal expiry and invalidation.

Full integration with live market data, portfolio information, and persistent audit workflows remains necessary.

4.5 Backtesting and Signal Management

Development includes:

- Historical backtesting.
- Strategy performance measurements.
- Simulated entries and exits.
- Commission and slippage assumptions.
- Equity and drawdown tracking.
- Out-of-sample evaluation support.
- Walk-forward testing support.
- Signal lifecycle management.

The frontend Backtesting Lab and reporting pages still require verified backend and historical-data integration. Performance figures must never be fabricated.

5. Public Website — 12 Pages

The confirmed public website plan contains:

1. Dashboard — Market Overview and Intelligence
2. Markets — Crypto and Forex Markets
3. Market Screener — Advanced Asset Filtering
4. Asset Details — Individual Market Analysis
5. Technical Analysis — Indicators and Chart Studies
6. Trading Signals — BUY, SELL, WAIT and NO TRADE
7. Signal History — Past Signals and Outcomes
8. Strategy Library — Strategy Catalogue
9. Strategy Details — Rules and Configurations
10. Backtesting Lab — Historical Strategy Testing
11. Performance Reports — Metrics and Comparisons
12. Risk Analytics — Exposure and Risk Analysis

The repository contains the planned frontend routes. Some controls and sections remain previews or placeholders until their backend data services are integrated.

The interface must distinguish verified live information from unavailable, experimental, or illustrative information.

6. System Architecture

Layer| Technology
Frontend| Next.js
UI Library| React
Frontend Language| TypeScript
Backend| Python
Backend Framework| FastAPI
Data Validation| Pydantic
Database| PostgreSQL
ORM| SQLAlchemy
Migrations| Alembic
Cache| Redis
Containerization| Docker
Orchestration| Docker Compose
Backend Testing| Pytest
Frontend Testing| Vitest
CI/CD| GitHub Actions

The backend is intended to provide market data, analysis, strategy evaluation, risk validation, and signal services to the frontend.

PostgreSQL is the primary relational database. Redis supports caching and application services.

7. Eight-Phase Development Roadmap

UTIS follows the locked eight-phase development roadmap:

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Intelligence and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Testing and Production Readiness

The planned implementation files for all eight phases have been developed. Phase 8 contains a locked 24-file implementation sequence.

Completing planned files or passing CI does not automatically mean every feature is fully integrated or production-ready.

8. Current Project Status

Overall Status: Active Development — Production Not Approved

Implemented Work

- Eight-phase project structure.
- Backend foundation and database models.
- Cryptocurrency market-data provider modules.
- Large analysis and indicator module collection.
- Eight strategy families.
- Risk-management and decision-support components.
- Backtesting and signal-management components.
- Twelve planned frontend routes.
- Phase 8 24-file implementation sequence.
- Frontend build and configuration.
- GitHub Actions testing and deployment workflows.
- Backend "/signals/strategies" endpoint.
- Backend "/signals/generate" endpoint.
- Backend "/signals/live" endpoint using Binance raw candles and UTIS StrategyEngine.

Latest GitHub Verification

Latest verified commit:

"1c94dc43c14a8f5f836f7fef7d9533c40c43aa80"

Commit message: "Update signals.py"

Latest verified GitHub Actions results:

Workflow| Result
UTIS Foundation Checks| Success
UTIS Phase 8 Tests| Success
UTIS Model Validation| Success
UTIS Schema Consistency Test| Success
Deploy UTIS Website| Success

Latest verified result: 5/5 workflows successful.

These results verify the configured automated checks for that commit. They do not independently prove production deployment, live provider reliability, trading profitability, or complete feature integration.

Known Limitations

Area| Current Status
Crypto market coverage| Limited hard-coded frontend pairs; full discovery pending
Forex data| Provider integration incomplete
Live market integration| End-to-end verification pending
Frontend LiveSignals| Backend integration and removal of independent frontend signal calculation pending
Crypto signals| Backend live endpoint implemented; broader live verification pending
Forex signals| Not yet available as a verified integrated service
Signal history| Persistent backend archive integration pending
Technical analysis| Full calculation and live-data validation pending
Backtesting| Backend and historical-data integration pending
Performance reports| Real calculations and report integration pending
Risk analytics| Live portfolio and risk-data integration pending
Production operations| Security, monitoring, backups, and recovery verification pending
Vercel deployment| Production configuration and verification pending

9. Repository Structure

High-level repository layout:

UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/
├── .github/
│   └── workflows/
├── backend/
│   ├── app/
│   ├── migrations/
│   ├── tests/
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── app/
│   ├── lib/
│   ├── tests/
│   ├── package.json
│   └── tsconfig.json
├── .env.example
├── .gitignore
├── docker-compose.yml
├── PHASE_1_README.md
├── PHASE_2_README.md
├── PHASE_3_README.md
├── PHASE_4_README.md
├── PHASE_5_README.md
├── PHASE_6_README.md
├── PHASE_7_README.md
├── PHASE_8_README.md
├── PRODUCTION_CHECKLIST.md
├── RELEASE_READINESS.md
└── README.md

This is a high-level overview, not an exhaustive file listing.

10. Local Development

The repository includes Docker Compose configuration for local development.

Expected local service addresses:

Service| Local Address
Frontend| http://localhost:3000
Backend API| http://localhost:8000
API Documentation| http://localhost:8000/docs
Backend Health Check| http://localhost:8000/api/v1/health

These addresses apply to the configured local development environment.

Backend Checks

From the backend directory:

python -m pip install -r requirements.txt
python -m pytest -q
python -m compileall -q app tests

Frontend Checks

From the frontend directory:

npm install
npm test
npm run typecheck
npm run build

Use the checked-in project configuration as the source of truth for dependencies and commands.

11. Configuration and Security

Security is a critical requirement.

- Never commit API keys or passwords.
- Keep private credentials in protected environment variables.
- Never expose backend secrets in frontend code.
- Restrict database and Redis access.
- Protect private API operations with authentication and authorization.
- Validate incoming market data.
- Handle stale data, missing candles, and provider outages safely.
- Apply appropriate rate limits.
- Use HTTPS in production.
- Restrict CORS to approved origins.
- Review dependency security.
- Maintain backups and recovery procedures.

These requirements must be verified against the actual implementation before production approval.

12. Production Readiness Checklist

Before production approval, complete:

1. Full source-code and architecture audit.
2. Authentication and authorization review.
3. Database, Redis, and secret-management review.
4. Verified cryptocurrency and Forex provider connectivity.
5. Full-market instrument discovery.
6. Market-data accuracy and reliability checks.
7. Indicator and strategy calculation validation.
8. Look-ahead bias and data-leakage checks.
9. Decision-engine and risk-control verification.
10. Backtesting assumptions and performance validation.
11. Frontend/backend integration testing.
12. Monitoring, backup, and recovery testing.
13. Deployment and rollback verification.
14. Formal release approval.

The authoritative release decision is maintained in "RELEASE_READINESS.md".

Release Status

- Phase 8 planned implementation: Completed.
- Latest configured GitHub Actions: 5/5 successful.
- Complete source-code audit: Pending.
- Production security verification: Pending.
- Live market-data verification: Pending.
- Infrastructure and recovery verification: Pending.
- Formal production approval: Not granted.

Current Release Decision: NOT APPROVED.

See:

- "PHASE_8_README.md"
- "PRODUCTION_CHECKLIST.md"
- "RELEASE_READINESS.md"

13. Trading Risk Disclaimer

UTIS is a market-analysis and informational trading-signal software project.

- Signals may be inaccurate, delayed, or invalidated.
- Historical performance does not guarantee future results.
- Backtests are simulations and may not reflect real execution conditions.
- Market data may be delayed, incomplete, or unavailable.
- Cryptocurrency and Forex trading involve substantial financial risk.
- Users are responsible for their own trading decisions.

UTIS does not guarantee profits and does not execute automatic real-money trades.

14. Project Links

GitHub Repository

https://github.com/stackorbitstudio/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM

Public Website

https://stackorbitstudio.github.io/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/

---

Universal Trading Intelligence System (UTIS)

Analyze the Market. Evaluate the Risk. Generate Intelligence.
