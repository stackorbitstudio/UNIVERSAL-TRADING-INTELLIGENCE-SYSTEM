
"""Create initial UTIS database schema.

Revision ID: 0001_initial
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all initial UTIS database tables."""

    op.create_table(
        "market_instruments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("symbol", sa.String(length=50), nullable=False),
        sa.Column("market_type", sa.String(length=20), nullable=False),
        sa.Column("base_asset", sa.String(length=30), nullable=False),
        sa.Column("quote_asset", sa.String(length=30), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "provider",
            "symbol",
            name="uq_market_provider_symbol",
        ),
        sa.CheckConstraint(
            "market_type IN ('crypto', 'forex')",
            name="check_market_instrument_type",
        ),
        sa.CheckConstraint(
            "length(trim(symbol)) > 0",
            name="check_market_symbol",
        ),
        sa.CheckConstraint(
            "length(trim(base_asset)) > 0 "
            "AND length(trim(quote_asset)) > 0",
            name="check_market_assets",
        ),
        sa.CheckConstraint(
            "base_asset <> quote_asset",
            name="check_market_distinct_assets",
        ),
        sa.CheckConstraint(
            "length(trim(provider)) > 0",
            name="check_market_provider",
        ),
    )

    op.create_table(
        "strategy_registry",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("strategy_key", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=30), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("family", sa.String(length=50), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("supported_timeframes", sa.JSON(), nullable=False),
        sa.Column("parameters", sa.JSON(), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "strategy_key",
            "version",
            name="uq_strategy_key_version",
        ),
        sa.CheckConstraint(
            "family IN ("
            "'trend', 'momentum', 'price_action', "
            "'mean_reversion', 'market_structure', "
            "'liquidity', 'volume', 'advanced'"
            ")",
            name="check_strategy_family",
        ),
        sa.CheckConstraint(
            "length(trim(strategy_key)) > 0",
            name="check_strategy_key",
        ),
        sa.CheckConstraint(
            "length(trim(version)) > 0",
            name="check_strategy_version",
        ),
        sa.CheckConstraint(
            "length(trim(name)) > 0",
            name="check_strategy_name",
        ),
    )

    op.create_table(
        "market_candles",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("timeframe", sa.String(length=10), nullable=False),
        sa.Column("open_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("close_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open_price", sa.Numeric(30, 12), nullable=False),
        sa.Column("high_price", sa.Numeric(30, 12), nullable=False),
        sa.Column("low_price", sa.Numeric(30, 12), nullable=False),
        sa.Column("close_price", sa.Numeric(30, 12), nullable=False),
        sa.Column("volume", sa.Numeric(35, 12), nullable=False),
        sa.Column(
            "volume_type",
            sa.String(length=30),
            nullable=False,
        ),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["instrument_id"],
            ["market_instruments.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "instrument_id",
            "timeframe",
            "open_time",
            name="uq_candle_instrument_time",
        ),
        sa.CheckConstraint(
            "timeframe IN ('1m', '5m', '15m', '30m', "
            "'1h', '4h', '1d', '1w')",
            name="check_candle_timeframe",
        ),
        sa.CheckConstraint(
            "high_price >= low_price",
            name="check_candle_high_low",
        ),
        sa.CheckConstraint(
            "high_price >= open_price AND high_price >= close_price",
            name="check_candle_high",
        ),
        sa.CheckConstraint(
            "low_price <= open_price AND low_price <= close_price",
            name="check_candle_low",
        ),
        sa.CheckConstraint(
            "open_price > 0 AND high_price > 0 "
            "AND low_price > 0 AND close_price > 0",
            name="check_candle_positive_prices",
        ),
        sa.CheckConstraint(
            "volume >= 0",
            name="check_candle_volume",
        ),
        sa.CheckConstraint(
            "close_time > open_time",
            name="check_candle_time_order",
        ),
    )

    op.create_table(
        "trading_signals",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("instrument_id", sa.Integer(), nullable=False),
        sa.Column("timeframe", sa.String(length=10), nullable=False),
        sa.Column("direction", sa.String(length=20), nullable=False),
        sa.Column("entry_price", sa.Numeric(30, 12), nullable=True),
        sa.Column("stop_loss", sa.Numeric(30, 12), nullable=True),
        sa.Column("take_profit_targets", sa.JSON(), nullable=True),
        sa.Column("signal_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("strategy_key", sa.String(length=100), nullable=False),
        sa.Column("strategy_version", sa.String(length=30), nullable=False),
        sa.Column("reasoning", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"],
            ["market_instruments.id"],
        ),
        sa.ForeignKeyConstraint(
            ["strategy_key", "strategy_version"],
            [
                "strategy_registry.strategy_key",
                "strategy_registry.version",
            ],
            name="fk_signal_registered_strategy",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "direction IN ('BUY', 'SELL', 'WAIT', 'NO_TRADE')",
            name="check_signal_direction",
        ),
        sa.CheckConstraint(
            "timeframe IN ('1m', '5m', '15m', '30m', "
            "'1h', '4h', '1d', '1w')",
            name="check_signal_timeframe",
        ),
        sa.CheckConstraint(
            "signal_score >= 0 AND signal_score <= 100",
            name="check_signal_score",
        ),
        sa.CheckConstraint(
            "entry_price IS NULL OR entry_price > 0",
            name="check_signal_entry_price",
        ),
        sa.CheckConstraint(
            "stop_loss IS NULL OR stop_loss > 0",
            name="check_signal_stop_loss",
        ),
        sa.CheckConstraint(
            "expires_at > created_at",
            name="check_signal_expiry",
        ),
        sa.CheckConstraint(
            "direction NOT IN ('BUY', 'SELL') OR "
            "(entry_price IS NOT NULL AND stop_loss IS NOT NULL)",
            name="check_signal_required_risk_prices",
        ),
        sa.CheckConstraint(
            "direction <> 'BUY' OR stop_loss < entry_price",
            name="check_buy_stop_loss_position",
        ),
        sa.CheckConstraint(
            "direction <> 'SELL' OR stop_loss > entry_price",
            name="check_sell_stop_loss_position",
        ),
    )

    op.create_table(
        "signal_events",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("signal_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.String(length=30), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("event_data", sa.JSON(), nullable=True),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["signal_id"],
            ["trading_signals.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "event_type IN ("
            "'CREATED', 'ACTIVE', 'TARGET_HIT', "
            "'STOP_LOSS_HIT', 'CLOSED', "
            "'EXPIRED', 'INVALIDATED'"
            ")",
            name="check_signal_event_type",
        ),
    )

    # Create indexes
    op.create_index(
        "ix_market_instruments_id",
        "market_instruments",
        ["id"],
    )
    op.create_index(
        "ix_market_instruments_symbol",
        "market_instruments",
        ["symbol"],
    )
    op.create_index(
        "ix_market_instruments_market_type",
        "market_instruments",
        ["market_type"],
    )
    op.create_index(
        "ix_strategy_registry_strategy_key",
        "strategy_registry",
        ["strategy_key"],
    )
    op.create_index(
        "ix_strategy_enabled_family",
        "strategy_registry",
        ["is_enabled", "family"],
    )
    op.create_index(
        "ix_market_candles_instrument_id",
        "market_candles",
        ["instrument_id"],
    )
    op.create_index(
        "ix_candle_instrument_time",
        "market_candles",
        ["instrument_id", "timeframe", "open_time"],
    )
    op.create_index(
        "ix_trading_signals_instrument_id",
        "trading_signals",
        ["instrument_id"],
    )
    op.create_index(
        "ix_signal_instrument_created",
        "trading_signals",
        ["instrument_id", "created_at"],
    )
    op.create_index(
        "ix_signal_events_signal_id",
        "signal_events",
        ["signal_id"],
    )
    op.create_index(
        "ix_signal_event_signal_time",
        "signal_events",
        ["signal_id", "occurred_at"],
    )


def downgrade() -> None:
    """Remove the initial UTIS database schema."""

    op.drop_table("signal_events")
    op.drop_table("trading_signals")
    op.drop_table("market_candles")
    op.drop_table("strategy_registry")
    op.drop_table("market_instruments")
