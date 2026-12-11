
from app.models import Base


EXPECTED_TABLES = {
    "market_instruments",
    "market_candles",
    "trading_signals",
    "signal_events",
    "strategy_registry",
}


def validate_models():
    """Validate registered database models and relationships."""

    registered_tables = set(Base.metadata.tables.keys())

    missing_tables = EXPECTED_TABLES - registered_tables

    if missing_tables:
        raise RuntimeError(
            f"Missing database models: {sorted(missing_tables)}"
        )

    for table in Base.metadata.tables.values():
        for foreign_key in table.foreign_keys:
            if foreign_key.column.table not in Base.metadata.tables.values():
                raise RuntimeError(
                    f"Invalid foreign key in table: {table.name}"
                )

    print("UTIS database model validation passed.")

    for table_name in sorted(registered_tables):
        print(f"Registered table: {table_name}")


if __name__ == "__main__":
    validate_models()
              
