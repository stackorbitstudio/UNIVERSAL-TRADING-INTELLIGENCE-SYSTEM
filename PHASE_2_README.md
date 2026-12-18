UTIS Phase 2 — Market Data Infrastructure

Purpose

Phase 2 builds the market-data infrastructure responsible for collecting, validating, normalizing, storing and maintaining market data.

UTIS is intended to support both cryptocurrency and Forex markets.

Implemented Components

- Market-data provider interface.
- Provider registry.
- Provider lifecycle manager.
- Binance provider.
- Coinbase provider.
- Kraken provider.
- Provider HTTP client utilities.
- Provider error handling and retries.
- Market-data schemas.
- Symbol normalization.
- Timeframe mapping.
- Market-data collection.
- Multi-provider aggregation.
- Rate limiting.
- Data-quality validation.
- Candle deduplication.
- Data freshness monitoring.
- Historical data services.
- Backfill and gap detection.
- Gap repair and coverage reporting.
- Market-data caching and metrics.

Current Audit Status

INCOMPLETE — NOT APPROVED AS FINAL

The repository contains substantial market-data infrastructure, but important integration gaps remain.

Confirmed Gaps

1. The default provider factory currently registers Binance only.
2. Coinbase and Kraken provider files exist, but are not registered by the current default factory.
3. No actual Forex market-data provider implementation was found in the provider directory.
4. Forex is accepted as a market type in the data schema, but that alone does not provide live Forex data.
5. Full end-to-end collection and persistence for both markets still require verification.

Remaining Work

- Implement and integrate a suitable Forex data provider.
- Complete configurable provider registration.
- Verify Coinbase and Kraken integration.
- Verify provider failover and recovery.
- Verify symbol mapping for Crypto and Forex.
- Verify candle collection across supported timeframes.
- Verify historical data retrieval and backfill.
- Verify missing-candle detection and repair.
- Verify rate limits and provider error handling.
- Verify live data quality and persistence.

Important Files

- "backend/app/market_data/providers/"
- "backend/app/market_data/schemas.py"
- "backend/app/market_data/normalizer.py"
- "backend/app/market_data/collector.py"
- "backend/app/market_data/pipeline.py"
- "backend/app/market_data/aggregator.py"
- "backend/app/market_data/history_service.py"
- "backend/app/market_data/gap_repair.py"
- "backend/app/market_data/quality.py"

Completion Rule

Phase 2 can only be marked COMPLETE when Crypto and Forex data sources are implemented, correctly registered, integrated, and tested end to end.

Current decision: Significant infrastructure exists, but both-market integration is incomplete.
