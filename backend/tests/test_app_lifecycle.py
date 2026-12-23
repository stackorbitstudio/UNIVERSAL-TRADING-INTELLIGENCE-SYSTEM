
import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient


# Test-only fallback. No real database connection is used.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app import main


@pytest.fixture
def infrastructure(monkeypatch):
    """Mock all external infrastructure used by the application lifespan."""

    database_engine = MagicMock()
    connection = MagicMock()

    database_engine.connect.return_value.__enter__.return_value = (
        connection
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(return_value=True)

    close_redis = AsyncMock()

    provider_manager = MagicMock()
    provider_manager.start = MagicMock()
    provider_manager.close = AsyncMock()

    monkeypatch.setattr(main, "engine", database_engine)
    monkeypatch.setattr(main, "redis_client", redis_service)
    monkeypatch.setattr(
        main,
        "close_redis_connection",
        close_redis,
    )
    monkeypatch.setattr(
        main,
        "MarketDataProviderManager",
        lambda: provider_manager,
    )

    return {
        "database": database_engine,
        "connection": connection,
        "redis": redis_service,
        "close_redis": close_redis,
        "manager": provider_manager,
    }


def test_lifespan_starts_and_stops_all_services(infrastructure):
    """Successful startup initializes services and shutdown cleans them."""

    manager = infrastructure["manager"]

    with TestClient(main.app) as client:
        assert client.get("/").status_code == 200

        assert (
            main.app.state.market_data_provider_manager
            is manager
        )

        manager.start.assert_called_once()
        infrastructure["redis"].ping.assert_awaited_once()
        infrastructure["connection"].execute.assert_called_once()

    assert main.app.state.market_data_provider_manager is None

    manager.close.assert_awaited_once()
    infrastructure["close_redis"].assert_awaited_once()
    infrastructure["database"].dispose.assert_called_once()


def test_database_startup_failure_still_cleans_resources(
    infrastructure,
):
    """Database failure prevents startup but does not skip cleanup."""

    infrastructure["database"].connect.side_effect = RuntimeError(
        "Database unavailable"
    )

    with pytest.raises(RuntimeError):
        with TestClient(main.app):
            pytest.fail("Application startup should have failed.")

    infrastructure["manager"].start.assert_not_called()
    infrastructure["manager"].close.assert_not_awaited()

    infrastructure["close_redis"].assert_awaited_once()
    infrastructure["database"].dispose.assert_called_once()


def test_redis_startup_failure_prevents_provider_start(
    infrastructure,
):
    """Redis failure prevents provider initialization and cleans up."""

    infrastructure["redis"].ping.side_effect = RuntimeError(
        "Redis unavailable"
    )

    with pytest.raises(RuntimeError):
        with TestClient(main.app):
            pytest.fail("Application startup should have failed.")

    infrastructure["manager"].start.assert_not_called()
    infrastructure["manager"].close.assert_not_awaited()

    infrastructure["close_redis"].assert_awaited_once()
    infrastructure["database"].dispose.assert_called_once()


def test_provider_start_failure_attempts_provider_cleanup(
    infrastructure,
):
    """Partial provider startup is followed by provider cleanup."""

    infrastructure["manager"].start.side_effect = RuntimeError(
        "Provider registration failed"
    )

    with pytest.raises(RuntimeError):
        with TestClient(main.app):
            pytest.fail("Application startup should have failed.")

    infrastructure["manager"].start.assert_called_once()
    infrastructure["manager"].close.assert_awaited_once()

    infrastructure["close_redis"].assert_awaited_once()
    infrastructure["database"].dispose.assert_called_once()

    assert main.app.state.market_data_provider_manager is None


def test_provider_shutdown_failure_does_not_skip_other_cleanup(
    infrastructure,
):
    """Provider cleanup failure must not prevent Redis or DB cleanup."""

    infrastructure["manager"].close.side_effect = RuntimeError(
        "Provider shutdown failed"
    )

    with TestClient(main.app) as client:
        assert client.get("/").status_code == 200

    infrastructure["manager"].close.assert_awaited_once()
    infrastructure["close_redis"].assert_awaited_once()
    infrastructure["database"].dispose.assert_called_once()

    assert main.app.state.market_data_provider_manager is None
