import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


# Provide a test-only database URL before importing application modules.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app.api import health as health_api


@pytest.fixture
def client():
    """Create an isolated test application without starting its lifespan."""
    test_app = FastAPI()
    test_app.include_router(
        health_api.router,
        prefix="/api/v1",
    )

    with TestClient(test_app) as test_client:
        yield test_client


def install_healthy_services(monkeypatch):
    """Install mocked healthy PostgreSQL and Redis services."""
    database_engine = MagicMock()
    connection = MagicMock()

    database_engine.connect.return_value.__enter__.return_value = (
        connection
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(return_value=True)

    monkeypatch.setattr(
        health_api,
        "engine",
        database_engine,
    )
    monkeypatch.setattr(
        health_api,
        "redis_client",
        redis_service,
    )

    return database_engine, connection, redis_service


def test_liveness_does_not_check_external_services(
    client,
    monkeypatch,
):
    database_engine = MagicMock()
    database_engine.connect.side_effect = AssertionError(
        "Liveness must not access PostgreSQL."
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(
        side_effect=AssertionError(
            "Liveness must not access Redis."
        )
    )

    monkeypatch.setattr(
        health_api,
        "engine",
        database_engine,
    )
    monkeypatch.setattr(
        health_api,
        "redis_client",
        redis_service,
    )

    response = client.get("/api/v1/live")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "alive"
    assert body["service"] == "UTIS API"
    assert body["version"] == "0.1.0"
    assert "timestamp" in body
    assert "components" not in body

    database_engine.connect.assert_not_called()
    redis_service.ping.assert_not_awaited()


def test_readiness_returns_healthy_when_all_services_work(
    client,
    monkeypatch,
):
    database_engine, connection, redis_service = (
        install_healthy_services(monkeypatch)
    )

    response = client.get("/api/v1/ready")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "healthy"
    assert body["components"] == {
        "database": "healthy",
        "redis": "healthy",
    }

    database_engine.connect.assert_called_once()
    connection.execute.assert_called_once()
    redis_service.ping.assert_awaited_once()


def test_readiness_returns_503_when_database_fails(
    client,
    monkeypatch,
):
    database_engine = MagicMock()
    database_engine.connect.side_effect = RuntimeError(
        "Database unavailable"
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(return_value=True)

    monkeypatch.setattr(
        health_api,
        "engine",
        database_engine,
    )
    monkeypatch.setattr(
        health_api,
        "redis_client",
        redis_service,
    )

    response = client.get("/api/v1/ready")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"] == {
        "database": "unavailable",
        "redis": "healthy",
    }

    redis_service.ping.assert_awaited_once()


def test_readiness_returns_503_when_redis_fails(
    client,
    monkeypatch,
):
    database_engine, connection, redis_service = (
        install_healthy_services(monkeypatch)
    )

    redis_service.ping.side_effect = RuntimeError(
        "Redis unavailable"
    )

    response = client.get("/api/v1/ready")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"] == {
        "database": "healthy",
        "redis": "unavailable",
    }

    database_engine.connect.assert_called_once()
    connection.execute.assert_called_once()
    redis_service.ping.assert_awaited_once()


def test_readiness_returns_503_when_both_services_fail(
    client,
    monkeypatch,
):
    database_engine = MagicMock()
    database_engine.connect.side_effect = RuntimeError(
        "Database unavailable"
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(
        side_effect=RuntimeError("Redis unavailable")
    )

    monkeypatch.setattr(
        health_api,
        "engine",
        database_engine,
    )
    monkeypatch.setattr(
        health_api,
        "redis_client",
        redis_service,
    )

    response = client.get("/api/v1/ready")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"] == {
        "database": "unavailable",
        "redis": "unavailable",
    }


def test_legacy_health_endpoint_remains_compatible(
    client,
    monkeypatch,
):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "healthy"
    assert body["service"] == "UTIS API"
    assert body["components"] == {
        "database": "healthy",
        "redis": "healthy",
    }


def test_health_endpoints_reject_post_requests(client):
    for endpoint in (
        "/api/v1/live",
        "/api/v1/ready",
        "/api/v1/health",
    ):
        response = client.post(endpoint)

        assert response.status_code == 405


def test_health_response_contains_environment_and_utc_timestamp(
    client,
    monkeypatch,
):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/ready")

    assert response.status_code == 200

    body = response.json()

    assert isinstance(body["environment"], str)
    assert body["environment"].strip()

    from datetime import datetime

    timestamp = datetime.fromisoformat(body["timestamp"])

    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset().total_seconds() == 0
