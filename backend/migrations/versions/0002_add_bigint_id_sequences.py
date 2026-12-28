
"""Add automatic ID sequences to BigInteger primary keys.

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
    """Configure PostgreSQL sequences for BigInteger primary keys."""

    for table in TABLES:
        sequence = f"{table}_id_seq"

        op.execute(
            f'CREATE SEQUENCE "{sequence}"'
        )

        op.execute(
            f'''
            ALTER TABLE "{table}"
            ALTER COLUMN "id"
            SET DEFAULT nextval('" {sequence} "'::regclass)
            '''.replace(f'" {sequence} "', f'"{sequence}"')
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
                '"{sequence}"',
                COALESCE((SELECT MAX(id) FROM "{table}"), 0) + 1,
                false
            )
            '''
        )


def downgrade() -> None:
    """Remove the sequences and their column defaults."""

    for table in reversed(TABLES):
        sequence = f"{table}_id_seq"

        op.execute(
            f'''
            ALTER TABLE "{table}"
            ALTER COLUMN "id" DROP DEFAULT
            '''
        )

        op.execute(
            f'DROP SEQUENCE "{sequence}"'
        )
        
