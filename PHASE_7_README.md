
# UTIS — Phase 7: Public Website & Dashboard

## 1. Overview

Phase 7 builds the public-facing website and dashboard for the Universal Trading Intelligence System (UTIS).

The website provides a central interface for viewing market information, experimental trading signals, strategy descriptions, and backtesting report summaries.

UTIS supports:
- Cryptocurrency markets
- Forex markets
- Trading signals
- Strategy information
- Backtesting reports
- Market data status and freshness information

UTIS is an analytical and signal-only system. It does not execute live trades.

## 2. Phase 7 Objectives

The objectives of this phase are:

1. Create the main public dashboard.
2. Provide navigation between website sections.
3. Display cryptocurrency and forex market information.
4. Present trading signals with entry, stop-loss, take-profit, and risk/reward information.
5. Provide a strategy library.
6. Display backtesting report summaries when actual reports are available.
7. Create reusable frontend components.
8. Establish frontend API utilities and shared TypeScript types.
9. Provide loading and error handling screens.
10. Maintain clear risk disclosures and experimental-data warnings.

## 3. Implemented Website Sections

### Main Dashboard
- UTIS branding and navigation
- Dashboard overview
- Market overview
- Trading signal overview
- Important system disclaimers

### Market Overview
- Cryptocurrency market data
- Forex exchange-rate information
- Market filters
- Connection and data freshness status
- Provider information

### Trading Signals
- Signal direction
- Entry price
- Stop-loss
- Take-profit
- Risk/reward ratio
- Signal timestamps
- Experimental signal warnings

### Strategy Library
- Strategy descriptions
- Experimental strategy identification
- Planned strategy information

### Backtesting Dashboard
- Backtesting summary component
- Performance metric presentation
- Empty state when no actual report is available
- Sample-data identification

## 4. Frontend Structure

The Phase 7 files are organized as follows:

```text
frontend/
├── app/
│   ├── components/
│   │   ├── SiteHeader.tsx
│   │   ├── DashboardOverview.tsx
│   │   ├── LiveMarket.tsx
│   │   ├── MarketFilters.tsx
│   │   ├── MarketStatus.tsx
│   │   ├── LiveSignals.tsx
│   │   ├── SignalCard.tsx
│   │   ├── StrategyLibrary.tsx
│   │   └── BacktestSummary.tsx
│   ├── signals/
│   │   └── page.tsx
│   ├── strategies/
│   │   └── page.tsx
│   ├── backtesting/
│   │   └── page.tsx
│   ├── markets/
│   │   └── page.tsx
│   ├── page.tsx
│   ├── layout.tsx
│   ├── globals.css
│   ├── loading.tsx
│   └── error.tsx
└── lib/
    ├── strategy.ts
    ├── api.ts
    ├── types.ts
    └── format.ts
```

## 5. API Integration

The frontend includes a reusable API utility layer.

File:
`frontend/lib/api.ts`

Current API configuration:
- Environment variable: `NEXT_PUBLIC_UTIS_API_URL`
- Default development URL: `http://localhost:8000`
- API prefix: `/api/v1`
- Request timeout: 15 seconds

The backend currently exposes its health endpoint.

Market, signal, and backtesting API integration must be completed when the corresponding backend endpoints become available.

The frontend must not display unavailable backend data as verified live system output.

## 6. Data Sources and Status

The current market and experimental signal components use public market-data sources from the browser.

Important limitations:
- Third-party API availability can change.
- Providers may apply rate limits.
- Forex data availability and response formats require verification.
- Market data may become delayed or unavailable.
- Experimental signals are not verified production signals.

Data freshness and connection status should be communicated accurately.

## 7. Security and Risk Disclosures

UTIS is an educational and analytical trading intelligence system.

The website must:
- Never request users' exchange passwords or private trading keys.
- Never claim guaranteed trading profits.
- Never present experimental signals as verified performance.
- Clearly identify hypothetical backtesting results.
- Avoid exposing backend secrets in frontend code.
- Use HTTPS for production API communication.
- Validate all data received from external providers and backend APIs.

## 8. Testing and Verification

The following checks are required before production release:

1. Install frontend dependencies.
2. Run the frontend production build.
3. Resolve TypeScript errors.
4. Verify all website routes.
5. Test responsive layouts on mobile and desktop.
6. Test loading and error states.
7. Test market-data availability and freshness.
8. Verify API integration with the backend.
9. Test navigation and filters.
10. Review security and risk disclosures.

Creating the files does not mean these tests have passed.

## 9. Known Integration Work

The following work remains subject to integration and testing:

- Connect the dashboard overview and header to the homepage.
- Integrate market filters with actual displayed market rows.
- Verify third-party Forex data provider requirements.
- Review market refresh and component lifecycle behavior.
- Integrate market, signal, and backtesting pages with backend APIs.
- Validate shared TypeScript types against actual API responses.
- Confirm all pages build and render correctly.
- Verify the production deployment.

## 10. Phase 7 Completion Criteria

Phase 7 file creation is complete when all 22 planned files exist at their exact paths.

Full phase completion additionally requires:
- Successful production build
- Working navigation and pages
- Verified market-data behavior
- Correct loading and error handling
- Responsive layout testing
- Backend API integration where available
- Security and disclosure review

## 11. Important Disclaimer

UTIS provides analytical information and experimental trading signals.

Trading involves substantial financial risk. Historical backtesting results do not guarantee future performance.

Users are responsible for their own trading and investment decisions.

---

**Project:** Universal Trading Intelligence System (UTIS)

**Phase:** 7 — Public Website & Dashboard

**Status:** File creation pending verification and integration testing.
