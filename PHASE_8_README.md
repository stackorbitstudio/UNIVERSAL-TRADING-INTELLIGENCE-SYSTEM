UTIS Phase 8 — Testing and Production Readiness

Purpose

Phase 8 establishes the testing and release-readiness checks for the Universal Trading Intelligence System (UTIS).

UTIS supports cryptocurrency and Forex market analysis and informational trading signals. Its initial architecture does not execute real-money trades.

The purpose of this phase is to verify that the implemented components behave correctly, identify integration problems, and document the checks required before production deployment.

Phase 8 Scope

This phase covers:

- Analysis indicator tests
- Market data tests
- Strategy tests
- Decision engine tests
- API tests
- Security tests
- Production-safety tests
- Backtesting tests
- Signal-management tests
- Frontend smoke tests
- Frontend market-data tests
- Backend integration tests
- Data-integrity tests
- Continuous integration workflows
- Production configuration and release documentation

Phase 8 File Sequence

The locked implementation sequence contains 24 files:

1. "backend/tests/test_analysis_indicators.py"
2. "backend/tests/test_market_data.py"
3. "backend/tests/test_strategies.py"
4. "backend/tests/test_decision_engine.py"
5. "backend/tests/test_api.py"
6. "backend/tests/test_security.py"
7. "backend/tests/test_production_safety.py"
8. "backend/pytest.ini"
9. "backend/requirements.txt"
10. "backend/tests/test_backtesting.py"
11. "backend/tests/test_signal_management.py"
12. "frontend/package.json"
13. "frontend/tsconfig.json"
14. "frontend/tests/frontend-smoke.test.ts"
15. "frontend/tests/market-data.test.ts"
16. ".github/workflows/phase-8-tests.yml"
17. ".github/workflows/deploy.yml"
18. ".env.example"
19. ".gitignore"
20. "PRODUCTION_CHECKLIST.md"
21. "backend/tests/test_integration.py"
22. "backend/tests/test_data_integrity.py"
23. "PHASE_8_README.md"
24. "RELEASE_READINESS.md"

Running Backend Tests

Requirements:

- Python 3.12 or newer
- Backend dependencies installed from "backend/requirements.txt"

Commands:

cd backend
python -m pip install -r requirements.txt
python -m pytest -q

Check Python syntax:

cd backend
python -m compileall -q app tests

Running Frontend Tests

Requirements:

- Node.js 20 or newer
- npm

Commands:

cd frontend
npm install
npm test
npm run typecheck
npm run build

The frontend test command uses Vitest.

GitHub Actions

The Phase 8 workflow is:

".github/workflows/phase-8-tests.yml"

It runs:

- Backend dependency installation
- Python syntax checks
- Backend pytest suite
- Frontend dependency installation
- Frontend tests
- TypeScript checks
- Frontend production build

The workflow runs on pushes to "main", pull requests targeting "main", and manual workflow dispatch.

Other repository workflows also check schema consistency, foundation requirements, model validation, and website deployment.

Production Safety Requirements

Before any production release:

- Review all test results.
- Resolve release-blocking failures.
- Verify authentication and authorization.
- Secure database and Redis credentials.
- Verify market-data provider reliability.
- Check stale, missing, duplicate, and invalid market data.
- Review indicator and strategy calculations.
- Verify risk controls and signal validation.
- Review backtesting assumptions and limitations.
- Verify production environment configuration.
- Confirm secrets are not exposed in frontend code or Git history.
- Review deployment, monitoring, backups, and recovery procedures.

Refer to "PRODUCTION_CHECKLIST.md" for the production verification checklist.

Important Limitations

Passing automated tests does not prove that a trading strategy is profitable.

Historical backtesting results do not guarantee future performance.

A green GitHub Actions status does not automatically approve a production release.

All production requirements must be reviewed and verified separately.

Phase 8 Completion

Phase 8 is complete only after all 24 files have been implemented, committed, and verified in the locked sequence.

The final release decision must be documented in:

"RELEASE_READINESS.md"

UTIS initial operating mode: informational cryptocurrency and Forex trading signals only. No automatic real-money trade execution.
