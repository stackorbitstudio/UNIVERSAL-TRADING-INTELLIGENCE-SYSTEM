
# Universal Trading Intelligence System (UTIS)

**A Multi-Market Trading Intelligence and Analysis Platform**

UTIS (Universal Trading Intelligence System) is a cloud-oriented trading intelligence project designed for cryptocurrency and Forex markets.

Its purpose is to collect and validate market data, analyze market conditions, evaluate trading strategies, apply risk controls, and generate structured informational trading signals.

> **Important:** UTIS is an analytical and informational system. Its initial operating mode is signal-only. It does not automatically execute real-money trades.

---

## Table of Contents

- [Project Vision](#project-vision)
- [Supported Markets](#supported-markets)
- [Core Capabilities](#core-capabilities)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Development Phases](#development-phases)
- [Current Project Status](#current-project-status)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Running Backend Tests](#running-backend-tests)
- [Running Frontend Checks](#running-frontend-checks)
- [GitHub Actions](#github-actions)
- [Configuration and Security](#configuration-and-security)
- [Production Readiness](#production-readiness)
- [Trading Risk Disclaimer](#trading-risk-disclaimer)

---

## Project Vision

The long-term vision of UTIS is to develop a professional trading intelligence platform that can:

- Collect historical and live market data.
- Support cryptocurrency and Forex markets.
- Validate and normalize incoming market data.
- Analyze trends, momentum, volatility, volume, and price action.
- Calculate technical indicators and statistical measurements.
- Evaluate multiple independent trading strategies.
- Combine analytical results into structured decisions.
- Apply risk-management rules before generating signals.
- Perform historical backtesting and performance analysis.
- Track signal history and signal lifecycle.
- Present market information through a public dashboard.

The system is intended to support research, analysis, education, and informed decision-making. It does not promise profitable trading results.

---

## Supported Markets

### Cryptocurrency

The system is designed to support cryptocurrency market data, including:

- Market prices
- Trading volume
- Historical candles
- Live market updates
- Technical analysis
- Trading signals

### Forex

The system is designed to support foreign exchange market data, including:

- Currency pairs
- Exchange rates
- Historical price data
- Market analysis
- Technical indicators
- Trading signals

Actual provider availability and production connectivity must be verified separately before release.

---

## Signal Types

UTIS uses the following signal directions:

| Signal | Meaning |
|---|---|
| BUY | Potential upward trading opportunity |
| SELL | Potential downward trading opportunity |
| WAIT | Wait for further confirmation |
| NO_TRADE | No valid trading opportunity |

Signals are analytical outputs, not instructions or guarantees.

---

## Core Capabilities

### 1. Market Data Infrastructure

Designed to handle:

- Market data provider integration
- Live ticker collection
- Historical candle collection
- OHLCV data normalization
- Data validation
- Missing candle detection
- Duplicate data checks
- Historical data backfilling
- Provider health monitoring
- Rate-limit handling
- Caching
- Dataset preparation

### 2. Analysis Infrastructure

The analysis layer includes work on:

- OHLCV conversion and validation
- Technical indicator calculations
- Trend analysis
- Momentum analysis
- Volume analysis
- Volatility analysis
- Market structure
- Support and resistance
- Fibonacci analysis
- Liquidity sweep detection
- Fair Value Gap detection
- Order block detection
- Candle and price movement analysis
- Statistical return analysis
- Drawdown measurements
- Risk and volatility statistics

### 3. Strategy Library

The strategy architecture is intended to support independent strategy families:

- Trend Following
- Momentum Trading
- Price Action
- Mean Reversion
- Market Structure
- Liquidity Analysis
- Volume Analysis
- Quantitative Strategies

Individual strategies and their actual implementation status must be evaluated against the source code and tests.

### 4. Intelligence and Risk Engine

The planned intelligence and risk capabilities include:

- Multi-strategy evaluation
- Signal scoring
- Decision validation
- Entry analysis
- Stop-loss calculations
- Take-profit calculations
- Risk-to-reward evaluation
- Volatility-based risk controls
- Exposure and correlation checks
- Signal expiry
- Signal invalidation

### 5. Backtesting and Signal Management

The system includes development work for:

- Historical backtesting
- Strategy performance measurements
- Out-of-sample evaluation
- Walk-forward validation
- Paper-trading workflows
- Signal history
- Signal lifecycle management
- Drawdown statistics
- Performance reporting

Backtesting results must be interpreted carefully and do not guarantee future profitability.

### 6. Public Dashboard

The frontend is intended to provide:

- Market overview
- Cryptocurrency market information
- Forex market information
- Trading signals
- Signal history
- Market analysis
- Performance information
- Responsive web access

---

## System Architecture

UTIS uses a frontend-and-backend architecture.

### Frontend

The public-facing application presents market information, analysis, and informational signals.

### Backend

The backend is responsible for application services, market-data processing, analysis, strategy evaluation, risk validation, and signal management.

### Database and Cache

PostgreSQL is used as the primary relational database technology.

Redis is included for caching and supporting application services.

### Operating Mode

The initial architecture is designed for informational signals only.

External trading-account execution and automatic real-money order placement are not enabled as part of the initial operating mode.

Private credentials, database access, and administrative operations must remain protected.

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js |
| UI Library | React |
| Frontend Language | TypeScript |
| Backend | Python |
| Backend Framework | FastAPI |
| Data Validation | Pydantic |
| Database | PostgreSQL |
| Database ORM | SQLAlchemy |
| Migrations | Alembic |
| Cache | Redis |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Automated Testing | Pytest, Vitest |
| CI/CD | GitHub Actions |
| Runtime | Python 3.12+, Node.js 20+ |

Dependency versions are maintained in the project configuration files.

---

## Development Phases

UTIS follows an eight-phase development roadmap:

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Intelligence and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Testing and Production Readiness

The roadmap describes the project's development structure. Completion of a phase does not independently prove that every feature is production-ready.

---

## Current Project Status

**Phase 8 — Testing and Production Readiness**

The implementation of the locked Phase 8 sequence has been completed.

Phase 8 contains 24 files covering:

- Backend analysis indicator tests
- Market-data tests
- Strategy tests
- Decision-engine tests
- API tests
- Security tests
- Production-safety tests
- Backtesting tests
- Signal-management tests
- Backend integration tests
- Data-integrity tests
- Frontend smoke tests
- Frontend market-data tests
- Pytest configuration
- Backend dependencies
- Frontend configuration
- GitHub Actions testing workflow
- Deployment workflow
- Environment example
- Git ignore configuration
- Production checklist
- Phase 8 documentation
- Release-readiness documentation

### Automated Workflow Status

The latest Phase 8 completion verification recorded the following workflows as successful:

- UTIS Foundation Checks
- UTIS Model Validation
- UTIS Schema Consistency Test
- Deploy UTIS Website
- UTIS Phase 8 Tests

Last recorded verification commit:

`8522232785157ec0e505849a45a28b404d5a4837`

Workflow status can change with future commits. Always inspect the latest GitHub Actions runs before relying on a previous result.

### Important Current Status

- Phase 8 implementation: Completed.
- Complete master source-code audit: Pending.
- Production security verification: Pending.
- Live market-data verification: Pending.
- Infrastructure and recovery verification: Pending.
- Formal production approval: Not granted.

**UTIS is not currently approved for production release.**

See [PHASE_8_README.md](PHASE_8_README.md), [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md), and [RELEASE_READINESS.md](RELEASE_READINESS.md) for additional details.

---

## Repository Structure

The main project components include:

```text
UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/
│
├── .github/
│   └── workflows/
│       ├── phase-8-tests.yml
│       └── deploy.yml
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── pytest.ini
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   ├── tests/
│   ├── package.json
│   └── tsconfig.json
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── PHASE_8_README.md
├── PRODUCTION_CHECKLIST.md
└── RELEASE_READINESS.md
```

This is a high-level overview, not an exhaustive listing of every project file.

---

## Getting Started

### Requirements

Install the following tools in a development environment:

- Python 3.12 or newer
- Node.js 20 or newer
- npm
- Docker
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/stackorbitstudio/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM.git
cd UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM
```

### 2. Configure Environment Variables

Use `.env.example` as the configuration reference.

Create the required local environment configuration and provide valid development credentials.

Never commit real passwords, API keys, or private credentials.

### 3. Start the Development Environment

From the repository root:

```bash
docker compose up --build
```

### 4. Local Services

The configured development services are expected to use:

| Service | Local Address |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Backend API Documentation | http://localhost:8000/docs |
| Backend Health Check | http://localhost:8000/api/v1/health |

These addresses apply to the configured local development environment. Production URLs and availability must be verified separately.

---

## Running Backend Tests

From the repository root:

```bash
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
```

### Python Syntax Check

```bash
python -m compileall -q app tests
```

The test configuration is maintained in:

`backend/pytest.ini`

---

## Running Frontend Checks

From the repository root:

```bash
cd frontend
npm install
```

### Run Frontend Tests

```bash
npm test
```

### TypeScript Check

```bash
npm run typecheck
```

### Production Build Check

```bash
npm run build
```

The frontend test suite uses Vitest.

---

## GitHub Actions

UTIS uses GitHub Actions to automate project validation and deployment workflows.

The Phase 8 testing workflow is located at:

`.github/workflows/phase-8-tests.yml`

It includes:

- Backend dependency installation
- Python syntax validation
- Backend Pytest execution
- Frontend dependency installation
- Frontend tests
- TypeScript validation
- Frontend production build

Other workflows handle foundation checks, schema consistency, model validation, and website deployment.

A successful workflow indicates that its configured automated jobs passed. It does not independently establish security, strategy profitability, or production readiness.

---

## Configuration and Security

Security is a critical requirement for UTIS.

Development and production environments must follow these principles:

- Never commit API keys or passwords.
- Keep private credentials in protected environment configuration.
- Never expose backend secrets in frontend code.
- Restrict database and Redis access.
- Protect private API operations with appropriate authentication and authorization.
- Validate incoming market data.
- Apply appropriate rate limits.
- Use HTTPS in production.
- Restrict CORS to approved origins.
- Review dependency security.
- Protect deployment credentials.
- Maintain backups and recovery procedures.

Security requirements must be verified against the actual implementation before production approval.

---

## Production Readiness

Production deployment requires more than successful automated tests.

Before approval, the project must undergo a complete review covering:

1. Source-code and architecture audit.
2. Authentication and authorization verification.
3. Database and Redis security review.
4. Cryptocurrency and Forex provider connectivity.
5. Market-data accuracy and reliability.
6. Indicator and strategy calculation review.
7. Look-ahead bias and data-leakage checks.
8. Decision-engine and risk-control verification.
9. Backtesting assumptions and limitations.
10. Production environment configuration.
11. Monitoring and alerting.
12. Backup and recovery testing.
13. Deployment and rollback procedures.
14. Final release approval.

The authoritative release decision is recorded in:

`RELEASE_READINESS.md`

**Current release decision: NOT APPROVED.**

---

## Trading Risk Disclaimer

UTIS is a software development, market-analysis, and trading-intelligence project.

- Trading signals are not guaranteed to be accurate.
- Historical results do not guarantee future performance.
- Backtesting can differ from real-world market conditions.
- Market data can be delayed, incomplete, or incorrect.
- Cryptocurrency and Forex trading involve substantial financial risk.
- Users are responsible for their own trading decisions.

UTIS must not be represented as a guaranteed-profit system.

The initial operating mode is informational signals only, without automatic real-money trade execution.

---

## Project Repository

GitHub:

https://github.com/stackorbitstudio/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM

Public Website:

https://stackorbitstudio.github.io/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM/

---

**Universal Trading Intelligence System (UTIS)**

*Analyze the Market. Evaluate the Risk. Generate Intelligence.*
