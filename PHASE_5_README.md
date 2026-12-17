UTIS — Phase 5: Risk Management

1. Overview

Phase 5 introduces the risk-management and decision-support components of the Universal Trading Intelligence System (UTIS).

Its purpose is to evaluate proposed trading signals, calculate risk-related values, enforce configurable risk limits, and determine whether a trade is approved, rejected, or awaiting manual approval.

This phase supports both cryptocurrency and forex market workflows through market-independent risk calculations and configurable inputs.

Important: UTIS is a signal and analysis system. This phase does not execute trades, place orders, transfer funds, or connect directly to an exchange or broker.

---

2. Phase Objectives

The Phase 5 implementation provides:

- Strategy signal scoring and directional decision support.
- ATR-based stop-loss calculation.
- Reward/risk ratio calculation and validation.
- Risk-based position sizing.
- Portfolio exposure calculation.
- Correlation analysis.
- Drawdown calculation and validation.
- Volatility measurement.
- Liquidity assessment.
- Transaction-cost estimation.
- Centralized risk-limit evaluation.
- Trade-risk validation.
- Manual approval and rejection handling.
- Portfolio-level risk assessment.
- A central risk-management engine.

---

3. File Structure

The phase contains the following implementation files:

Risk models and decision support

- "backend/app/risk/models.py"
- "backend/app/risk/scoring.py"
- "backend/app/risk/decision.py"

Stop-loss, take-profit and position sizing

- "backend/app/risk/stop_loss.py"
- "backend/app/risk/take_profit.py"
- "backend/app/risk/reward_risk.py"
- "backend/app/risk/position_sizing.py"

Portfolio and market risk calculations

- "backend/app/risk/exposure.py"
- "backend/app/risk/correlation.py"
- "backend/app/risk/drawdown.py"
- "backend/app/risk/volatility.py"
- "backend/app/risk/liquidity.py"
- "backend/app/risk/costs.py"

Validation and approval

- "backend/app/risk/limits.py"
- "backend/app/risk/validator.py"
- "backend/app/risk/approval.py"
- "backend/app/risk/portfolio.py"
- "backend/app/risk/engine.py"

Automated tests

- "backend/tests/test_risk_management.py"

---

4. Component Responsibilities

4.1 Shared Risk Models

"models.py" defines shared data structures:

- "RiskProfile"
- "RiskContext"
- "RiskAssessment"

It provides configurable risk settings, trade context information, and standardized assessment results.

4.2 Strategy Scoring

"scoring.py" combines strategy confidence values using configurable weights.

It calculates:

- BUY score
- SELL score
- Directional score
- Strategy agreement percentage
- Score margin
- Signal eligibility

WAIT and NO_TRADE signals do not contribute directional support.

4.3 Trading Decision

"decision.py" converts scoring results into:

- BUY
- SELL
- WAIT
- NO_TRADE

Scoring eligibility is not equivalent to final risk approval. A BUY or SELL decision must still pass the risk-management process.

4.4 Stop-Loss

"stop_loss.py" calculates ATR-based stop-loss levels using historical OHLCV candles.

It supports:

- Configurable ATR period
- ATR multiplier
- Minimum stop distance
- Maximum stop distance
- BUY and SELL stop-loss positioning

4.5 Take-Profit

"take_profit.py" calculates take-profit levels using configured reward/risk requirements and trade direction.

4.6 Reward/Risk

"reward_risk.py" calculates and validates the reward-to-risk ratio against configurable minimum and maximum values.

4.7 Position Sizing

"position_sizing.py" calculates position size using account equity, configured risk percentage, and stop-loss distance.

It also supports a maximum position-value percentage.

4.8 Portfolio Exposure

"exposure.py" calculates existing and proposed position exposure relative to account equity.

It checks configured exposure limits.

4.9 Correlation

"correlation.py" provides Pearson correlation calculations and correlation analysis for portfolio risk assessment.

4.10 Drawdown

"drawdown.py" calculates drawdown from supplied equity observations and evaluates configured drawdown limits.

4.11 Volatility

"volatility.py" measures market volatility from supplied price observations and applies configurable volatility checks.

4.12 Liquidity

"liquidity.py" assesses supplied liquidity observations against configured liquidity requirements.

4.13 Transaction Costs

"costs.py" estimates trade transaction costs using configured cost inputs, including spread, fees, and slippage-related assumptions supported by the implementation.

4.14 Risk Limits

"limits.py" evaluates centralized risk constraints using the supplied trade context and risk profile.

4.15 Risk Validator

"validator.py" coordinates trade-risk checks and produces a standardized risk-validation result.

The default configuration requires take-profit information and rejects WAIT and NO_TRADE signals as trade entries.

4.16 Approval

"approval.py" handles final approval states:

- "APPROVED"
- "REJECTED"
- "PENDING"

Failed risk validation cannot be overridden by manual approval.

Manual denial rejects an otherwise validated trade. When configured, unresolved manual approval remains pending.

Current limitation: "manual_approval_risk_percent" is validated as a configuration value but is not yet used to trigger manual review. Account-equity-based risk percentage calculation is not available through the approval interface.

4.17 Portfolio Assessment

"portfolio.py" combines portfolio exposure calculations and approval results.

Position values and account equity must already be expressed in the same account currency. Currency conversion is outside this component's responsibility.

4.18 Central Risk Engine

"engine.py" coordinates:

1. Risk context and profile.
2. Trade-risk validation.
3. Final approval evaluation.
4. Combined validation and approval results.

It exposes "RiskEngine" and the convenience function "evaluate_trade".

---

5. Default Risk Profile

The shared "RiskProfile" defines these default values:

Parameter| Default
Risk per trade| 1%
Maximum risk per trade| 2%
Maximum portfolio exposure| 20%
Maximum drawdown| 10%
Minimum reward/risk ratio| 1.5
Maximum open positions| 10
Maximum correlation| 0.85
Maximum spread| 20 bps
Maximum slippage| 10 bps
Stop-loss required| Yes

These are configurable software defaults, not guaranteed optimal trading settings or financial recommendations.

Individual components may also define their own configuration values.

---

6. Risk Evaluation Workflow

The central risk workflow is:

1. Receive a proposed trade context.
2. Validate symbol, market, timeframe, direction and account inputs.
3. Receive or calculate the required risk metrics.
4. Evaluate centralized risk limits.
5. Validate stop-loss and take-profit requirements.
6. Check risk amount, position size and reward/risk ratio when supplied.
7. Check exposure, correlation and drawdown metrics when supplied.
8. Produce a risk-validation result.
9. Apply the configured approval policy.
10. Return the final approval status and reasons.

Approval outcomes

Status| Meaning
APPROVED| Risk validation passed and approval requirements were satisfied.
REJECTED| Risk validation failed or approval was explicitly denied.
PENDING| Risk validation passed but required manual approval is unresolved.

A pending result is not an approved trade.

---

7. Data and Calculation Requirements

The risk components depend on valid input data.

Important requirements include:

- Positive account equity.
- Valid positive prices for BUY and SELL trade contexts.
- Correct stop-loss positioning relative to entry price.
- Chronologically ordered candles for ATR calculations.
- Valid finite Decimal values for risk calculations.
- Consistent account-currency units for portfolio exposure calculations.
- Sufficient historical observations for statistical calculations.
- Valid spread, slippage and other cost inputs.

Missing or invalid inputs must not be interpreted as evidence that a trade is safe.

---

8. Testing

Phase 5 includes automated tests in:

"backend/tests/test_risk_management.py"

The tests cover:

- Valid trade approval.
- Excessive per-trade risk rejection.
- Low reward/risk rejection.
- Excessive portfolio exposure rejection.
- Manual approval pending status.
- Manual approval of a validated trade.
- Manual denial of a validated trade.
- Invalid risk context types.
- Invalid risk amount types.
- Convenience-function behavior.
- Custom risk profiles.
- Missing take-profit rejection.
- WAIT signal rejection.

Run the focused test module from the backend environment:

pytest backend/tests/test_risk_management.py -v

The test suite verifies implemented behavior. Passing tests do not by themselves establish profitability, market suitability, or production readiness.

---

9. Current Scope and Limitations

Phase 5 provides risk calculation, validation, decision support and approval components.

The following should not be assumed to be fully implemented merely because the phase files exist:

- Automatic integration with every market-data provider.
- Automatic calculation and delivery of every risk metric from live market data.
- Broker or exchange order execution.
- Live account equity and balance synchronization.
- Automatic currency conversion.
- Margin and liquidation management.
- Persistent manual approval records and reviewer identity.
- Complete portfolio monitoring and real-time risk updates.
- Production-grade alerting and audit infrastructure.
- Empirical validation of risk settings across market regimes.

Some engine metrics are supplied by the caller rather than automatically derived by the central engine.

These areas require further integration, testing and development.

---

10. Security and Operational Principles

- Risk validation must not be bypassed by manual approval.
- Rejected results must include reasons.
- Pending approval must not be treated as approval.
- Account and market inputs must be validated.
- Financial calculations should preserve Decimal precision where implemented.
- Credentials and private account information must not be committed to the public repository.
- Risk results should be auditable when persistent signal and approval storage is implemented.

---

11. Phase 5 Completion Criteria

Phase 5 source files and the focused test module are included in the repository.

GitHub Actions results should be checked against the latest commit before treating the phase as verified.

A successful CI run confirms that the configured automated checks passed for that commit. It does not establish that all components are integrated with live market data or ready for real-money trading.

Further integration, independent calculation verification, historical testing, paper trading and production-readiness work remain necessary.

---

12. Next Phase

Phase 6 — Backtesting and Signal Management

The next phase will build on the strategy and risk components to support historical strategy evaluation, signal lifecycle management, performance reporting and additional testing safeguards.

---

Project: Universal Trading Intelligence System (UTIS)
Phase: 5 — Risk Management
Markets: Cryptocurrency and Forex
System Type: Analysis, decision support and trading signals
Trade Execution: Not supported by this phase
