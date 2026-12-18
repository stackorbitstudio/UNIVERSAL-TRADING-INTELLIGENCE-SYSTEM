UTIS Production Readiness Checklist

This checklist defines the requirements that must be reviewed before deploying the Universal Trading Intelligence System (UTIS) to a production environment.

Important: A successful GitHub Actions run does not automatically mean the application is production-ready. Every applicable item must be verified.

---

1. Project and Release Readiness

- [ ] Confirm the intended release version.
- [ ] Review all changes included in the release.
- [ ] Confirm all required development phases are complete.
- [ ] Review unresolved bugs and known limitations.
- [ ] Confirm the production configuration is documented.
- [ ] Confirm the release notes are accurate.
- [ ] Confirm no unfinished feature is presented as production-ready.

2. Environment Configuration

- [ ] Set "UTIS_ENV" to the production environment.
- [ ] Configure "UTIS_APP_NAME".
- [ ] Confirm "UTIS_API_PREFIX".
- [ ] Configure the production database URL.
- [ ] Configure the production Redis URL.
- [ ] Configure the allowed production CORS origins.
- [ ] Configure the frontend API URL.
- [ ] Verify all required environment variables.
- [ ] Ensure development configuration is not used accidentally.
- [ ] Ensure ".env.example" contains placeholders only.

3. Secrets and Credential Security

- [ ] Remove development credentials from production configuration.
- [ ] Store database passwords securely.
- [ ] Store market-data provider credentials securely.
- [ ] Never expose private credentials through frontend variables.
- [ ] Confirm secret files are excluded from Git.
- [ ] Review repository history for accidentally committed secrets.
- [ ] Rotate any credential that may have been exposed.
- [ ] Restrict production credentials to authorized services.

4. Backend and API

- [ ] Confirm the FastAPI application starts successfully.
- [ ] Confirm API routes respond as expected.
- [ ] Verify the health-check endpoint.
- [ ] Verify request validation.
- [ ] Verify error handling.
- [ ] Verify API response consistency.
- [ ] Verify rate limiting where required.
- [ ] Verify authentication and authorization for private operations.
- [ ] Ensure internal errors do not expose secrets or sensitive information.
- [ ] Confirm production API documentation exposure is intentional.

5. Database and Redis

- [ ] Confirm PostgreSQL production connectivity.
- [ ] Confirm Redis production connectivity.
- [ ] Verify database migrations.
- [ ] Verify database schema consistency.
- [ ] Test database backup procedures.
- [ ] Test database restoration procedures.
- [ ] Confirm database access is restricted.
- [ ] Confirm Redis access is restricted.
- [ ] Verify connection failure handling.
- [ ] Verify persistence and recovery requirements.

6. Market Data Reliability

- [ ] Verify cryptocurrency market-data providers.
- [ ] Verify Forex market-data providers.
- [ ] Validate incoming OHLCV data.
- [ ] Verify timestamp and timezone handling.
- [ ] Detect missing candles.
- [ ] Detect duplicate candles.
- [ ] Detect invalid or incomplete market data.
- [ ] Verify provider failure handling.
- [ ] Verify rate-limit handling.
- [ ] Verify stale-data detection.
- [ ] Confirm signals cannot be generated from invalid or stale data.

7. Analysis and Strategy Validation

- [ ] Verify technical indicator calculations.
- [ ] Test indicator edge cases.
- [ ] Verify strategy output consistency.
- [ ] Verify chronological data processing.
- [ ] Prevent look-ahead bias.
- [ ] Prevent data leakage between training and testing datasets.
- [ ] Verify out-of-sample evaluation.
- [ ] Review strategy assumptions.
- [ ] Document known strategy limitations.
- [ ] Confirm unverified strategies are not represented as profitable.

8. Risk Management and Signal Safety

- [ ] Verify signal scoring and decision validation.
- [ ] Verify entry, stop-loss, and take-profit calculations.
- [ ] Verify risk-to-reward calculations.
- [ ] Verify signal expiry and invalidation.
- [ ] Verify exposure and correlation controls where implemented.
- [ ] Verify invalid signals are rejected.
- [ ] Verify risk checks cannot be bypassed.
- [ ] Confirm signals are informational outputs only.
- [ ] Confirm no real-money trade execution is enabled.
- [ ] Verify that production deployment cannot accidentally enable trade execution.

9. Backtesting and Performance

- [ ] Verify backtesting calculations.
- [ ] Include realistic trading costs where applicable.
- [ ] Review spread, slippage, and fee assumptions.
- [ ] Review Forex swap and cryptocurrency funding assumptions.
- [ ] Verify drawdown calculations.
- [ ] Verify performance statistics.
- [ ] Verify out-of-sample results.
- [ ] Document backtesting limitations.
- [ ] Never treat historical performance as a guarantee of future results.

10. Frontend and Public Website

- [ ] Verify production frontend build.
- [ ] Verify TypeScript checks.
- [ ] Verify frontend tests.
- [ ] Verify API connectivity.
- [ ] Verify market-data display.
- [ ] Verify signal display.
- [ ] Verify loading and error states.
- [ ] Verify mobile responsiveness.
- [ ] Verify that private credentials are not included in frontend bundles.
- [ ] Verify public pages do not expose private backend information.

11. Testing and Continuous Integration

- [ ] Run backend unit tests.
- [ ] Run market-data tests.
- [ ] Run strategy tests.
- [ ] Run decision-engine tests.
- [ ] Run API tests.
- [ ] Run security tests.
- [ ] Run production-safety tests.
- [ ] Run backtesting tests.
- [ ] Run signal-management tests.
- [ ] Run frontend tests.
- [ ] Run integration tests.
- [ ] Run data-integrity tests.
- [ ] Verify all required GitHub Actions workflows.
- [ ] Investigate and resolve all release-blocking failures.

12. Infrastructure and Deployment

- [ ] Verify production Docker configuration.
- [ ] Remove development-only passwords and settings.
- [ ] Verify production database networking.
- [ ] Verify production Redis networking.
- [ ] Configure HTTPS.
- [ ] Configure domain and DNS where applicable.
- [ ] Configure production health checks.
- [ ] Configure restart policies.
- [ ] Configure resource limits where appropriate.
- [ ] Verify deployment rollback procedures.
- [ ] Verify production logs and monitoring.
- [ ] Verify deployment permissions are restricted.

13. Monitoring and Incident Recovery

- [ ] Monitor backend availability.
- [ ] Monitor database availability.
- [ ] Monitor Redis availability.
- [ ] Monitor market-data provider health.
- [ ] Monitor stale or missing market data.
- [ ] Monitor signal-generation failures.
- [ ] Configure operational alerts.
- [ ] Document incident response procedures.
- [ ] Document recovery procedures.
- [ ] Verify backup restoration before release.

14. Final Release Approval

- [ ] All release-blocking tests pass.
- [ ] No unresolved critical security issues remain.
- [ ] Production secrets are configured securely.
- [ ] Database backup and recovery are verified.
- [ ] Market-data reliability is verified.
- [ ] Risk and signal-safety checks are verified.
- [ ] Production deployment configuration is reviewed.
- [ ] Known limitations are documented.
- [ ] Release approval is recorded.

---

Production Release Decision

Release status: NOT APPROVED until all mandatory production requirements have been verified.

A green GitHub Actions status alone is not production approval.

UTIS is intended to provide cryptocurrency and Forex market analysis and informational trading signals. It does not guarantee profitability and must not execute real-money trades in its initial signal-only architecture.
