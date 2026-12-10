
# Universal Trading Intelligence System (UTIS)

A multi-market trading research, analysis and signal
intelligence platform for Cryptocurrency and Forex.

## Project Vision

UTIS collects historical and live market data,
evaluates multiple independent trading strategies,
calculates risk, generates analytical signals,
and records their performance.

## Supported Markets

- Cryptocurrency
- Forex

## Core Capabilities

- Historical market data collection
- Live market data processing
- Technical analysis
- Fundamental analysis
- Multi-strategy decision engine
- Risk management
- Automated signal generation
- Historical backtesting
- Signal performance monitoring
- Public market analysis dashboard

## Technology Stack

### Frontend
- Next.js
- React
- TypeScript

### Backend
- Python
- FastAPI

### Infrastructure
- PostgreSQL
- Redis
- Docker
- GitHub Actions

## Architecture

The frontend is public-facing.

The backend, database, strategy configuration,
and administrative operations remain protected.

The initial system generates analytical signals only.
It does not execute real-money trades.

## Development Phases

1. Master Foundation
2. Market Data Infrastructure
3. Analysis Infrastructure
4. Strategy Library
5. Decision and Risk Engine
6. Backtesting and Signal Management
7. Public Dashboard
8. Testing and Production Deployment

## Development Status

Phase 1 - Foundation

## Getting Started

Requirements:

- Python 3.12+
- Node.js 20+
- Docker
- Docker Compose

Start the development environment:

    docker compose up --build

Frontend:

    http://localhost:3000

Backend API:

    http://localhost:8000

Backend health check:

    http://localhost:8000/api/v1/health

API documentation:

    http://localhost:8000/docs

## Security

Never commit real API keys, passwords,
database credentials, or private secrets.

Use environment variables for sensitive configuration.

## Important Notice

UTIS is a research and educational software project.

Generated signals are analytical outputs, not
guarantees of future market performance.

No automatic real-money trade execution is enabled.
