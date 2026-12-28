
# Universal Trading Intelligence System (UTIS)

**A Multi-Market Trading Intelligence and Analysis Platform**

UTIS is a trading intelligence platform being developed for cryptocurrency and Forex markets. It collects raw market data, validates it, evaluates market conditions through UTIS-owned analysis and strategy components, and generates structured trading signals.

**Core principle:** UTIS generates its own trading signals. External services are used only as raw market-data sources—not as sources of ready-made trading signals.

> **Current release status: Active Development — Not Approved for Production**

---

## 1. Project Vision

UTIS aims to provide:

- Live cryptocurrency and Forex market-data collection.
- Historical OHLCV market data.
- Technical indicators and quantitative analysis.
- Multiple independent UTIS trading strategies.
- BUY, SELL, WAIT, and NO TRADE decisions.
- Risk assessment and signal validation.
- Historical backtesting.
- Signal history and lifecycle tracking.
- Performance and risk analytics.
- A responsive multi-page public dashboard.

UTIS is an analytical platform. It does not guarantee profitable results or automatically execute real-money trades.

## 2. Supported Markets

### Cryptocurrency

Current development includes:

- Raw market ticker data.
- Historical OHLCV candle collection.
- Price and volume analysis.
- Technical indicators.
- Market screening.
- UTIS-generated trading signals.

The current frontend Live Market component requests selected cryptocurrency ticker data from Binance's public API.

**Current limitations:**
- The frontend uses a limited list of cryptocurrency pairs.
- Full exchange instrument discovery is pending.
- Complete frontend-to-backend live-data verification remains necessary.

### Forex

Current development includes:

- Currency-pair analysis infrastructure.
- Forex provider modules.
- USD-based reference exchange rates in the frontend.
- Currency-related market-data structures.

The frontend currently displays reference rates from an external exchange-rate service.

**Important limitations:**
- Reference exchange rates are not guaranteed executable broker quotes.
- Complete live Forex OHLCV integration is not verified.
- A complete Forex signal-generation workflow is not yet available as a verified integrated service.

Forex must not be represented as fully operational until its complete data and signal pipeline is verified.

## 3. UTIS Signal Generation Architecture

UTIS uses its own strategy engine to evaluate raw market data.

### Signal generation flow

1. External providers supply raw market data.
2. UTIS validates and prepares the data.
3. UTIS analysis components calculate indicators and market conditions.
4. UTIS StrategyEngine evaluates registered strategies.
5. UTIS produces its own analytical decisions.
6. Results are returned through UTIS signal services.

### Strict data-provider policy

- Binance is a raw market-data provider only.
- External providers must not supply ready-made trading signals to UTIS.
- Third-party BUY/SELL recommendations must never be presented as UTIS-generated signals.
- All trading decisions displayed as UTIS signals must originate from UTIS strategy logic.
- If UTIS cannot generate a valid result, the platform must clearly show that no valid signal is available.
- No fabricated signals, prices, performance figures, or historical outcomes are permitted.

### Signal types

| Decision | Meaning |
|---|---|
| BUY | Potential bullish opportunity |
| SELL | Potential bearish opportunity |
| WAIT | Further confirmation required |
| NO TRADE | No valid opportunity under current rules |

Signals are analytical outputs, not guaranteed trading instructions or executed orders.

### Backend signal endpoints

| Endpoint | Purpose |
|---|---|
| `GET /api/v1/signals/strategies` | Lists registered UTIS strategies |
| `GET /api/v1/signals/generate` | Evaluates supplied OHLCV data |
| `GET /api/v1/signals/live` | Collects raw Binance crypto candles and evaluates them through UTIS |

The live endpoint uses the UTIS StrategyEngine. It does not consume third-party ready-made signals.

**Current scope:** The verified live endpoint work is cryptocurrency-focused. A complete Forex live-signal pipeline remains pending.

## 4. Analysis and Strategy Infrastructure

### Analysis components

The repository contains development modules covering:

- Moving averages.
- Trend analysis.
- Momentum analysis.
- Volatility indicators.
- Volume analysis.
- Market structure.
- Support and resistance.
- Fibonacci analysis.
- Liquidity sweep detection.
- Fair Value Gap analysis.
- Order block analysis.
- Price action.
- Statistical return analysis.
- Drawdown and risk statistics.

The existence of a module does not by itself prove that every calculation is validated or connected to live market data.

### Strategy Library

Eight UTIS strategy families are represented:

1. Trend Following
2. Momentum
3. Price Action
4. Mean Reversion
5. Market Structure
6. Liquidity Analysis
7. Volume Analysis
8. Quantitative Strategies

Strategy results must be generated by UTIS logic. Their reliability and performance require historical and out-of-sample validation.

## 5. Risk, Backtesting and Signal Management

Development components cover:

- Signal scoring and validation.
- Entry and exit analysis.
- ATR-based stop-loss calculations.
- Take-profit calculations.
- Risk-to-reward evaluation.
- Position sizing.
- Exposure and correlation analysis.
- Drawdown and volatility measurements.
- Signal expiry and invalidation.
- Historical backtesting.
- Simulated entries and exits.
- Commission and slippage assumptions.
- Equity and drawdown tracking.

**Integration limitations:**

- Persistent signal-history storage is not yet verified end to end.
- Backtesting requires verified historical datasets and backend integration.
- Performance reports must use actual calculated results.
- Risk analytics must not display invented portfolio or exposure figures.

## 6. Public Website — 12 Pages

The planned public website contains these 12 pages:

| # | Page | Route |
|---:|---|---|
| 1 | Dashboard | `/` |
| 2 | Markets Overview | `/markets` |
| 3 | Market Screener | `/market-screener` |
| 4 | Asset Details | `/asset-details` |
| 5 | Technical Analysis | `/technical-analysis` |
| 6 | Trading Signals | `/signals` |
| 7 | Signal History | `/signal-history` |
| 8 | Strategy Library | `/strategies` |
| 9 | Strategy Details | `/strategy-details` |
| 10 | Backtesting Lab | `/backtesting` |
| 11 | Performance Reports | `/performance-reports` |
| 12 | Risk Analytics | `/risk-analytics` |

### Frontend development status

- All 12 planned page routes are present in the frontend.
- The purple, blue, and cyan visual theme has been applied across the majority of the planned page surfaces.
- The Trading Signals page has its themed page wrapper.
- LiveMarket has a themed raw-market-data interface.
- LiveSignals connects to the UTIS live-signal API for supported symbols.
- Remaining component-level styling and full functional integration still require completion and verification.

Some pages currently provide interface structures or previews. A visible page or control must not be treated as a fully operational feature until its actual data source and functionality are verified.

## 7. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js |
| UI | React |
| Frontend Language | TypeScript |
| Backend | Python |
| Backend Framework | FastAPI |
| Data Validation | Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Cache | Redis |
| Containers | Docker |
| Orchestration | Docker Compose |
| Backend Tests | Pytest |
| Frontend Tests | Vitest |
| CI/CD | GitHub Actions |

## 8. Eight-Phase Development Roadmap

UTIS follows the established eight-phase development structure:

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Intelligence and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Testing and Production Readiness

Phase implementation files and the Phase 8 implementation sequence have been developed.

Completion of planned files does not automatically mean that all features are integrated, validated, or production-ready.

## 9. Current Project Status

**Overall status: Active Development**

### Implemented development work

- Eight-phase project structure.
- Backend foundation and database models.
- Database migration infrastructure.
- Cryptocurrency market-data provider modules.
- Forex provider modules and reference-rate functionality.
- Analysis and indicator module collection.
- Eight strategy families.
- StrategyEngine and signal-generation endpoints.
- Risk-management and decision-support components.
- Backtesting and signal-management components.
- Twelve frontend page routes.
- Purple/blue/cyan frontend theme work.
- Live cryptocurrency ticker component.
- Frontend connection to the UTIS live-signal API.
- Phase 8 implementation sequence.
- GitHub Actions workflows.

### Latest GitHub verification

Latest verified commit:

`30b7a540531ea4a813bd6c933d01176ba3d6cdd8`

Commit message: `Update LiveMarket.tsx`

GitHub Actions runs returned for this commit:

| Workflow | Result |
|---|---|
| UTIS Schema Consistency Test | Success |
| UTIS Foundation Checks | Success |
| UTIS Phase 8 Tests | Success |
| UTIS Model Validation | Success |

**Verification note:** These four workflow results confirm the returned checks for this commit. A Frontend Tests workflow result was not present in that run list. These results do not prove complete frontend functionality, production deployment, live provider reliability, or trading profitability.

## 10. Known Remaining Work

| Area | Current status |
|---|---|
| Crypto market coverage | Limited selected pairs; full discovery pending |
| Forex reference rates | Available in frontend; not equivalent to broker quotes |
| Forex OHLCV pipeline | Complete integration pending |
| Crypto live signals | Backend endpoint implemented; full operational verification pending |
| Forex live signals | Complete integrated workflow pending |
| LiveSignals styling | Remaining component-level theme work |
| Signal history | Persistent archive integration pending |
| Technical analysis | Full live-data calculation verification pending |
| Backtesting | Verified historical-data integration pending |
| Performance reports | Real calculation and reporting integration pending |
| Risk analytics | Live portfolio and risk-data integration pending |
| Frontend tests | Latest commit's frontend test result not verified |
| Production deployment | Full deployment verification pending |
| Production security | Audit and verification pending |

## 11. Repository Structure

High-level repository layout:

```text
UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/
├── .github/
│   └── workflows/
├── backend/
│   ├── app/
│   ├── migrations/
│   ├── tests/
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
```

This is a high-level overview, not an exhaustive file listing.

## 12. Local Development

The repository includes Docker Compose configuration for local development.

| Service | Local address |
|---|---|
| Frontend | `http://localhost:3000` |
| Backend API | `http://localhost:8000` |
| API documentation | `http://localhost:8000/docs` |
| Backend health check | `http://localhost:8000/api/v1/health` |

These addresses apply to the configured local development environment.

### Backend checks

From the backend directory:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m compileall -q app tests
```

### Frontend checks

From the frontend directory:

```bash
npm install
npm test
npm run typecheck
npm run build
```

Use the checked-in project configuration as the source of truth for commands and dependencies.

## 13. Security and Production Requirements

- Never commit API keys or passwords.
- Store private credentials in protected environment variables.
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

These are production requirements and must be verified against the actual implementation.

## 14. Production Readiness

Before production approval, UTIS requires:

1. Complete source-code and architecture audit.
2. Authentication and authorization verification.
3. Database, Redis, and secret-management review.
4. Verified cryptocurrency and Forex provider connectivity.
5. Full instrument discovery.
6. Market-data accuracy and reliability checks.
7. Indicator and strategy calculation validation.
8. Look-ahead bias and data-leakage checks.
9. Signal decision and risk-control verification.
10. Backtesting and performance validation.
11. Frontend/backend integration testing.
12. Monitoring, backup, and recovery testing.
13. Deployment and rollback verification.
14. Formal release approval.

### Release decision

| Requirement | Status |
|---|---|
| Planned development structure | Implemented |
| Twelve frontend routes | Present |
| Frontend theme conversion | In progress |
| Configured GitHub checks | Four returned checks successful on latest commit |
| Complete source-code audit | Pending |
| Live market-data verification | Pending |
| Full Forex integration | Pending |
| Production security verification | Pending |
| Infrastructure and recovery verification | Pending |
| Formal production approval | Not granted |

**Current Release Decision: NOT APPROVED**

See `PHASE_8_README.md`, `PRODUCTION_CHECKLIST.md`, and `RELEASE_READINESS.md` for further project requirements.

## 15. Trading Risk Disclaimer

UTIS is market-analysis and informational trading-signal software.

- Signals may be inaccurate, delayed, or invalidated.
- Historical performance does not guarantee future results.
- Backtests are simulations and may not reflect real execution conditions.
- Market data may be delayed, incomplete, or unavailable.
- Cryptocurrency and Forex trading involve substantial financial risk.
- Users are responsible for their own trading decisions.

UTIS does not guarantee profits and does not automatically execute real-money trades.

## 16. Project Links

**GitHub Repository**

https://github.com/stackorbitstudio/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM

**Public Website**

https://stackorbitstudio.github.io/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/

---

**Universal Trading Intelligence System (UTIS)**

*Analyze the Market. Evaluate the Risk. Generate Intelligence.*
