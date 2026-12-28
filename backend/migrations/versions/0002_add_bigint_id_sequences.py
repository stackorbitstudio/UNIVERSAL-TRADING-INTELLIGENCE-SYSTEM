
"""Ensure automatic ID sequences for BigInteger primary keys.

Revision ID: 0002_bigint_id_sequences
Revises: 0001_initial
"""

from alembic import op


revision = "0002_bigint_id_sequences"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


TABLES = (
    "market_candles",
    "trading_signals",
    "signal_events",
)


def upgrade() -> None:
    """Ensure PostgreSQL ID sequences exist and are correctly configured."""

    for table in TABLES:
        sequence = f"{table}_id_seq"

        # The initial BIGINT primary-key migration may already have created
        # this sequence through PostgreSQL's SERIAL-style autoincrement.
        op.execute(f'CREATE SEQUENCE IF NOT EXISTS "{sequence}"')

        op.execute(
            f'''
            ALTER TABLE "{table}"
            ALTER COLUMN "id"
            SET DEFAULT nextval('"{sequence}"'::regclass)
            '''
        )

        op.execute(
            f'''
            ALTER SEQUENCE "{sequence}"
            OWNED BY "{table}"."id"
            '''
        )

        op.execute(
            f'''
            SELECT setval(
                '"{sequence}"'::regclass,
                COALESCE((SELECT MAX(id) FROM "{table}"), 0) + 1,
                false
            )
            '''
        )


def downgrade() -> None:
    """Restore the original automatic ID defaults without deleting sequences."""

    for table in TABLES:
        sequence = f"{table}_id_seq"

        # These sequences are also created by the initial BIGINT primary-key
        # schema. Keep them intact when reverting this configuration revision.
        op.execute(
            f'''
            ALTER TABLE "{table}"
            ALTER COLUMN "id"
            SET DEFAULT nextval('"{sequence}"'::regclass)
            '''
        )

        op.execute(
            f'''
            ALTER SEQUENCE "{sequence}"
            OWNED BY "{table}"."id"
            '''
        )
        
