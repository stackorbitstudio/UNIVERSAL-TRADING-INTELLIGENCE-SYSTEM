Universal Trading Intelligence System (UTIS)

A Multi-Market Trading Intelligence and Analysis Platform

UTIS is a cloud-oriented trading intelligence and market-analysis platform designed for cryptocurrency and Forex markets.

Its purpose is to collect and validate market data, analyze market conditions, evaluate trading strategies, apply risk controls, and generate structured informational trading signals.

«Important: UTIS is a signal-only platform. It does not automatically execute real-money trades or place orders through exchanges or brokers.»

---

1. Project Vision

The goal of UTIS is to develop a professional-grade trading intelligence platform that supports:

- Cryptocurrency and Forex market analysis.
- Live and historical market-data collection.
- Technical indicators and quantitative analysis.
- Multiple independent trading strategies.
- BUY, SELL, WAIT, and NO TRADE signals.
- Risk assessment and signal validation.
- Historical backtesting and performance analysis.
- Signal history and lifecycle tracking.
- A responsive public dashboard.

UTIS is designed for research, analysis, and informed decision-making. It does not guarantee profitable trading results.

---

2. Supported Markets

Cryptocurrency

The platform is designed to support:

- Live market prices.
- Trading volume and market statistics.
- Historical OHLCV candles.
- Technical analysis.
- Market screening.
- Trading signals.

Current limitation: The frontend currently displays a limited hard-coded list of five crypto pairs rather than discovering the complete exchange instrument list. The current experimental signal page evaluates BTC/USDT and ETH/USDT only.

Forex

The platform is designed to support:

- Currency pairs.
- Exchange rates.
- Historical OHLCV data.
- Technical analysis.
- Market indicators.
- Informational trading signals.

Current limitation: Forex provider integration is incomplete and reliable live Forex candle data is not yet available end-to-end. The existing frontend data integration requires correction and provider verification. A complete backend Forex provider workflow is still required.

Forex must not be described as live or fully operational until its provider, data format, refresh policy, and backend integration have been verified.

---

3. Signal Types

Signal| Meaning
BUY| Potential bullish opportunity
SELL| Potential bearish opportunity
WAIT| Wait for further confirmation
NO TRADE| No valid opportunity under current rules

Signals are analytical outputs, not guaranteed trading instructions or executed orders.

Current Signal Display

Signals are presented in two locations:

1. Dashboard: Signal Intelligence section.
2. Trading Signals: Dedicated "/signals" page.

The current experimental frontend signal implementation:

- Fetches Binance 4-hour candles.
- Evaluates BTC/USDT and ETH/USDT.
- Refreshes market requests periodically.
- Displays signal direction and strategy explanation.
- Displays entry price, stop-loss, and take-profit where available.
- Displays risk/reward information where valid.
- Shows the last closed candle timestamp.

Remaining work: Full crypto market signal coverage, Forex signals, backend signal delivery, and persistent signal history.

---

4. Core Capabilities

4.1 Market Data Infrastructure

Development includes:

- Market-data provider modules.
- Live ticker collection.
- Historical candle collection.
- OHLCV normalization.
- Data validation.
- Missing candle detection.
- Duplicate data checks.
- Historical data handling.
- Provider health monitoring.
- Rate-limit handling.
- Caching and dataset preparation.

Remaining work: Complete provider registration, Forex integration, full exchange instrument discovery, and end-to-end data verification.

4.2 Analysis Infrastructure

The repository contains a broad analysis and indicator codebase, including:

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

The existence of indicator modules does not independently prove that every formula, edge case, or live-data integration has been validated.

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

Strategy logic and performance require further historical, out-of-sample, and market-specific validation.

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

Full integration with live market data, portfolio information, and persistent approval/audit workflows remains necessary.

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

---

5. Public Website — 12 Pages

The confirmed UTIS website plan contains these 12 pages:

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

The 12 frontend routes are present in the repository. Some controls and sections remain previews or placeholders until their backend data services are integrated.

The interface must clearly distinguish verified live information from unavailable, experimental, or illustrative information.

---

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

---

7. Development Roadmap

UTIS follows the locked eight-phase development roadmap:

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Intelligence and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Testing and Production Readiness

Completing a phase's planned files does not automatically mean that all its features are integrated or production-ready.

---

8. Current Project Status

Overall Status: Active Development — Production Not Approved

Implemented Work

- Eight-phase project structure.
- Backend foundation and database models.
- Crypto market-data provider modules.
- Large analysis and indicator module collection.
- Eight strategy families.
- Risk-management and decision-support components.
- Backtesting and signal-management components.
- Twelve planned frontend routes.
- Phase 8 locked 24-file implementation sequence.
- Frontend Tailwind and PostCSS configuration.
- GitHub Actions testing and deployment workflows.

Known Limitations

Area| Current Status
Crypto market coverage| Five hard-coded frontend pairs; full market discovery required
Forex data| Provider integration incomplete
Backend provider registration| Not all provider modules are registered in the default workflow
Live market integration| End-to-end verification required
Crypto signals| Experimental coverage limited to BTC/USDT and ETH/USDT
Forex signals| Not yet available as a verified integrated service
Signal history| Persistent backend archive integration required
Technical analysis| Full calculation and live-data validation required
Backtesting| Backend and historical-data integration required
Performance reports| Real calculations and report data integration required
Risk analytics| Live portfolio and risk-data integration required
Production operations| Security, monitoring, backups, and recovery verification required
Vercel deployment| Production configuration and verification pending

Phase 8 — Testing and Production Readiness

The locked Phase 8 sequence contains 24 files covering:

- Backend indicator tests.
- Market-data tests.
- Strategy and decision-engine tests.
- API and security tests.
- Production-safety tests.
- Backtesting and signal-management tests.
- Backend integration and data-integrity tests.
- Frontend smoke and market-data tests.
- Testing and deployment workflows.
- Configuration and release documentation.

Previously verified GitHub Actions runs were successful. Always inspect the latest workflow runs after new commits; historical green checks do not guarantee current success.

Release Status

- Phase 8 implementation: Completed.
- Complete master source-code audit: Pending.
- Production security verification: Pending.
- Live market-data verification: Pending.
- Infrastructure and recovery verification: Pending.
- Formal production approval: Not granted.

Current Release Decision: NOT APPROVED.

See:

- "PHASE_8_README.md"
- "PRODUCTION_CHECKLIST.md"
- "RELEASE_READINESS.md"

---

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
├── PHASE_8_README.md
├── PRODUCTION_CHECKLIST.md
├── RELEASE_READINESS.md
└── README.md

This is a high-level overview, not an exhaustive file listing.

---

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

---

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

---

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

---

13. Trading Risk Disclaimer

UTIS is a market-analysis and informational trading-signal software project.

- Signals may be inaccurate, delayed, or invalidated.
- Historical performance does not guarantee future results.
- Backtests are simulations and may not reflect real execution conditions.
- Market data may be delayed, incomplete, or unavailable.
- Cryptocurrency and Forex trading involve substantial financial risk.
- Users are responsible for their own trading decisions.

UTIS does not guarantee profits and does not execute automatic real-money trades.

---

14. Project Links

GitHub Repository:

https://github.com/stackorbitstudio/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM

Public Website:

https://stackorbitstudio.github.io/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/

---

Universal Trading Intelligence System (UTIS)

Analyze the Market. Evaluate the Risk. Generate Intelligence.
