
from sqlalchemy import create_engine, inspect, text

from app.core.config import settings
from app.models import Base


EXPECTED_TABLES = {
    "market_instruments",
    "market_candles",
    "trading_signals",
    "signal_events",
    "strategy_registry",
}

EXPECTED_FOREIGN_KEYS = {
    "market_candles": {"market_instruments"},
    "trading_signals": {
        "market_instruments",
        "strategy_registry",
    },
    "signal_events": {"trading_signals"},
}


def test_database():
    """Test UTIS models against a real PostgreSQL database."""

    if settings.environment != "testing":
        raise RuntimeError(
            "Database integration tests require "
            "UTIS_ENV=testing."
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
        # Test database connection
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("PostgreSQL connection successful.")

        # Create tables in the temporary test database
        Base.metadata.create_all(engine)

        inspector = inspect(engine)

        # Verify required tables
        actual_tables = set(inspector.get_table_names())

        missing_tables = EXPECTED_TABLES - actual_tables

        if missing_tables:
            raise RuntimeError(
                f"Missing database tables: "
                f"{sorted(missing_tables)}"
            )

        print("All expected database tables exist.")

        # Verify foreign-key relationships
        for table_name, expected_targets in (
            EXPECTED_FOREIGN_KEYS.items()
        ):
            foreign_keys = inspector.get_foreign_keys(
                table_name
            )

            actual_targets = {
                foreign_key["referred_table"]
                for foreign_key in foreign_keys
            }

            missing_targets = (
                expected_targets - actual_targets
            )

            if missing_targets:
                raise RuntimeError(
                    f"Missing foreign keys in "
                    f"{table_name}: "
                    f"{sorted(missing_targets)}"
                )

        print("Foreign-key relationships verified.")
        print("UTIS PostgreSQL integration test passed.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_database()
