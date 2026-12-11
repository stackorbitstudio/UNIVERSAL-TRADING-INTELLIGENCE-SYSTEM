
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, insert
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.models import Base


def expect_integrity_error(connection, statement):
    """Verify that invalid database data is rejected."""

    try:
        with connection.begin_nested():
            connection.execute(statement)

    except IntegrityError:
        return

    raise AssertionError(
        "Database accepted invalid data unexpectedly."
    )


def test_data_integrity():
    """Test automatic IDs and database constraints."""

    if settings.environment != "testing":
        raise RuntimeError(
            "Data integrity tests require UTIS_ENV=testing."
        )

    database_url = settings.database_url

    if database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1,
        )

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
    )

    try:
        with engine.begin() as connection:

            tables = Base.metadata.tables

            # Insert a valid market instrument
            instrument = connection.execute(
                insert(tables["market_instruments"])
                .values(
                    symbol="UTIS_TEST",
                    market_type="crypto",
                    base_asset="BTC",
                    quote_asset="USD",
                    provider="test_provider",
                    is_active=True,
                )
                .returning(tables["market_instruments"].c.id)
            ).scalar_one()

            assert instrument > 0

            print("Market instrument ID generated.")

            # Insert a valid strategy
            connection.execute(
                insert(tables["strategy_registry"]).values(
                    strategy_key="test_strategy",
                    version="1.0",
                    name="Test Strategy",
                    family="trend",
                    description="Database integrity test.",
                    supported_timeframes=["1h"],
                    parameters={},
                    is_enabled=True,
                )
            )

            print("Strategy record inserted.")

            # Insert a valid candle
            candle = connection.execute(
                insert(tables["market_candles"])
                .values(
                    instrument_id=instrument,
                    timeframe="1h",
                    open_time=datetime.now(timezone.utc),
                    close_time=(
                        datetime.now(timezone.utc)
                        + timedelta(hours=1)
                    ),
                    open_price=100,
                    high_price=110,
                    low_price=95,
                    close_price=105,
                    volume=1000,
                    volume_type="provider_reported",
                    provider="test_provider",
                )
                .returning(tables["market_candles"].c.id)
            ).scalar_one()

            assert candle > 0

            print("Candle ID generated.")

            # Insert a valid trading signal
            signal = connection.execute(
                insert(tables["trading_signals"])
                .values(
                    instrument_id=instrument,
                    timeframe="1h",
                    direction="BUY",
                    entry_price=100,
                    stop_loss=95,
                    take_profit_targets=[{"price": 110}],
                    signal_score=80,
                    strategy_key="test_strategy",
                    strategy_version="1.0",
                    reasoning={"test": "valid signal"},
                    expires_at=(
                        datetime.now(timezone.utc)
                        + timedelta(days=1)
                    ),
                )
                .returning(tables["trading_signals"].c.id)
            ).scalar_one()

            assert signal > 0

            print("Trading signal ID generated.")

            # Insert a valid signal event
            event = connection.execute(
                insert(tables["signal_events"])
                .values(
                    signal_id=signal,
                    event_type="CREATED",
                    description="Test signal created.",
                    event_data={"test": True},
                )
                .returning(tables["signal_events"].c.id)
            ).scalar_one()

            assert event > 0

            print("Signal event ID generated.")

            # Reject an invalid market type
            expect_integrity_error(
                connection,
                insert(tables["market_instruments"]).values(
                    symbol="INVALID_TEST",
                    market_type="invalid",
                    base_asset="BTC",
                    quote_asset="USD",
                    provider="test_provider",
                    is_active=True,
                ),
            )

            print("Invalid market type rejected.")

            # Reject invalid candle prices
            expect_integrity_error(
                connection,
                insert(tables["market_candles"]).values(
                    instrument_id=instrument,
                    timeframe="1h",
                    open_time=datetime.now(timezone.utc),
                    close_time=(
                        datetime.now(timezone.utc)
                        + timedelta(hours=1)
                    ),
                    open_price=100,
                    high_price=90,
                    low_price=95,
                    close_price=100,
                    volume=100,
                    volume_type="provider_reported",
                    provider="test_provider",
                ),
            )

            print("Invalid candle prices rejected.")

            # Reject invalid signal direction
            expect_integrity_error(
                connection,
                insert(tables["trading_signals"]).values(
                    instrument_id=instrument,
                    timeframe="1h",
                    direction="INVALID",
                    entry_price=100,
                    stop_loss=95,
                    take_profit_targets=[],
                    signal_score=50,
                    strategy_key="test_strategy",
                    strategy_version="1.0",
                    reasoning={},
                    expires_at=(
                        datetime.now(timezone.utc)
                        + timedelta(days=1)
                    ),
                ),
            )

            print("Invalid signal direction rejected.")

            # Reject a candle with a missing parent instrument
            expect_integrity_error(
                connection,
                insert(tables["market_candles"]).values(
                    instrument_id=999999999,
                    timeframe="1h",
                    open_time=datetime.now(timezone.utc),
                    close_time=(
                        datetime.now(timezone.utc)
                        + timedelta(hours=1)
                    ),
                    open_price=100,
                    high_price=110,
                    low_price=95,
                    close_price=105,
                    volume=100,
                    volume_type="provider_reported",
                    provider="test_provider",
                ),
            )

            print("Invalid foreign key rejected.")

        print("UTIS data integrity tests passed.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_data_integrity()
          
