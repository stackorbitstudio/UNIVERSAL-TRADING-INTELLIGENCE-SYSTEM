
import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient


# The API application requires a database URL during import.
# This fallback is only for test collection when CI has not
# provided one. No database connection is opened by this file.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app.api import health as health_api
from app.main import app


@pytest.fixture(scope="module")
def client():
    """
    Create a TestClient without starting the application lifespan.

    API dependencies are mocked separately in each health test,
    so these tests do not require a running PostgreSQL or Redis.
    """
    test_client = TestClient(app)
    yield test_client
    test_client.close()


def install_healthy_services(monkeypatch):
    """Install mocked healthy database and Redis dependencies."""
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


# ==========================================================
# ROOT ENDPOINT
# ==========================================================

def test_root_endpoint_returns_successful_response(client):
    response = client.get("/")

    assert response.status_code == 200

    body = response.json()

    assert body == {
        "status": "online",
        "service": "Universal Trading Intelligence System",
        "version": "0.1.0",
    }


def test_root_endpoint_uses_json_response(client):
    response = client.get("/")

    assert response.headers["content-type"].startswith(
        "application/json"
    )


# ==========================================================
# HEALTH ENDPOINT - HEALTHY SERVICES
# ==========================================================

def test_health_endpoint_returns_healthy_status(
    client,
    monkeypatch,
):
    database_engine, connection, redis_service = (
        install_healthy_services(monkeypatch)
    )

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "healthy"
    assert body["service"] == "UTIS API"
    assert body["version"] == "0.1.0"

    assert body["components"] == {
        "database": "healthy",
        "redis": "healthy",
    }

    database_engine.connect.assert_called_once()
    connection.execute.assert_called_once()
    redis_service.ping.assert_awaited_once()


def test_health_endpoint_contains_environment(client, monkeypatch):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    body = response.json()

    assert isinstance(body["environment"], str)
    assert body["environment"].strip()


def test_health_endpoint_contains_valid_utc_timestamp(
    client,
    monkeypatch,
):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    timestamp = response.json()["timestamp"]

    from datetime import datetime

    parsed_timestamp = datetime.fromisoformat(timestamp)

    assert parsed_timestamp.tzinfo is not None
    assert parsed_timestamp.utcoffset().total_seconds() == 0


# ==========================================================
# HEALTH ENDPOINT - DATABASE FAILURE
# ==========================================================

def test_health_endpoint_returns_degraded_when_database_fails(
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

    response = client.get("/api/v1/health")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"]["database"] == "unavailable"
    assert body["components"]["redis"] == "healthy"

    redis_service.ping.assert_awaited_once()


# ==========================================================
# HEALTH ENDPOINT - REDIS FAILURE
# ==========================================================

def test_health_endpoint_returns_degraded_when_redis_fails(
    client,
    monkeypatch,
):
    database_engine = MagicMock()
    connection = MagicMock()

    database_engine.connect.return_value.__enter__.return_value = (
        connection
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

    response = client.get("/api/v1/health")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"]["database"] == "healthy"
    assert body["components"]["redis"] == "unavailable"


# ==========================================================
# HEALTH ENDPOINT - BOTH SERVICES FAIL
# ==========================================================

def test_health_endpoint_returns_degraded_when_both_services_fail(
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

    response = client.get("/api/v1/health")

    assert response.status_code == 503

    body = response.json()

    assert body["status"] == "degraded"
    assert body["components"] == {
        "database": "unavailable",
        "redis": "unavailable",
    }


# ==========================================================
# API ROUTE VALIDATION
# ==========================================================

def test_unknown_api_route_returns_404(client):
    response = client.get("/api/v1/unknown-route")

    assert response.status_code == 404


def test_health_endpoint_does_not_accept_post(client):
    response = client.post("/api/v1/health")

    assert response.status_code == 405


# ==========================================================
# CORS VALIDATION
# ==========================================================

def test_cors_allows_configured_frontend_origin(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:3000"
    )


def test_cors_rejects_unconfigured_frontend_origin(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400


def test_cors_rejects_disallowed_post_method(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400
