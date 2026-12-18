
import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError


# The application requires a database URL during import.
# This test-only fallback does not open a database connection.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app.core.config import Settings, settings
from app.api import health as health_api
from app.main import app


@pytest.fixture(scope="module")
def client():
    """Create a client without starting the database/Redis lifespan."""
    test_client = TestClient(app)
    yield test_client
    test_client.close()


def install_healthy_services(monkeypatch):
    """Mock external services so security tests need no live services."""
    database_engine = MagicMock()
    connection = MagicMock()

    database_engine.connect.return_value.__enter__.return_value = (
        connection
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(return_value=True)

    monkeypatch.setattr(health_api, "engine", database_engine)
    monkeypatch.setattr(health_api, "redis_client", redis_service)

    return database_engine, redis_service


# ==========================================================
# 1. REQUIRED DATABASE CONFIGURATION
# ==========================================================

def test_database_url_is_required(monkeypatch):
    """The application must not silently use a default DB password."""
    monkeypatch.delenv("UTIS_DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_database_url_can_be_loaded_from_environment(monkeypatch):
    database_url = (
        "postgresql://utis_test:strong_test_password"
        "@localhost:5432/utis_test"
    )

    monkeypatch.setenv("UTIS_DATABASE_URL", database_url)

    configured = Settings(_env_file=None)

    assert configured.database_url == database_url


def test_settings_use_configured_environment(monkeypatch):
    monkeypatch.setenv("UTIS_DATABASE_URL", "postgresql://test")
    monkeypatch.setenv("UTIS_ENV", "testing")

    configured = Settings(_env_file=None)

    assert configured.environment == "testing"


# ==========================================================
# 2. CORS ORIGIN CONFIGURATION
# ==========================================================

def test_cors_origins_parse_json_environment_value(monkeypatch):
    monkeypatch.setenv("UTIS_DATABASE_URL", "postgresql://test")
    monkeypatch.setenv(
        "UTIS_CORS_ORIGINS",
        '["https://utis.example.com", "https://app.utis.example.com"]',
    )

    configured = Settings(_env_file=None)

    assert configured.cors_origins == [
        "https://utis.example.com",
        "https://app.utis.example.com",
    ]


def test_cors_origins_parse_comma_separated_value(monkeypatch):
    monkeypatch.setenv("UTIS_DATABASE_URL", "postgresql://test")
    monkeypatch.setenv(
        "UTIS_CORS_ORIGINS",
        "https://one.example.com, https://two.example.com",
    )

    configured = Settings(_env_file=None)

    assert configured.cors_origins == [
        "https://one.example.com",
        "https://two.example.com",
    ]


def test_cors_allows_configured_origin(client):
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


def test_cors_rejects_untrusted_origin(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400


def test_cors_rejects_post_method(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400


def test_cors_rejects_put_method(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "PUT",
        },
    )

    assert response.status_code == 400


def test_cors_does_not_enable_credentials(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert "access-control-allow-credentials" not in response.headers


def test_cors_rejects_unapproved_custom_header(client):
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "x-admin-token",
        },
    )

    assert response.status_code == 400


# ==========================================================
# 3. SECRET EXPOSURE PROTECTION
# ==========================================================

def test_root_endpoint_does_not_expose_database_url(client):
    response = client.get("/")

    assert response.status_code == 200

    response_text = response.text

    assert settings.database_url not in response_text
    assert "password" not in response_text.lower()
    assert "secret" not in response_text.lower()


def test_health_endpoint_does_not_expose_database_credentials(
    client,
    monkeypatch,
):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    response_text = response.text

    assert settings.database_url not in response_text
    assert "password" not in response_text.lower()
    assert "secret" not in response_text.lower()


def test_health_endpoint_does_not_expose_redis_url(
    client,
    monkeypatch,
):
    install_healthy_services(monkeypatch)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert settings.redis_url not in response.text


def test_root_response_contains_only_public_service_information(client):
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "status": "online",
        "service": "Universal Trading Intelligence System",
        "version": "0.1.0",
    }


# ==========================================================
# 4. HTTP METHOD RESTRICTIONS
# ==========================================================

@pytest.mark.parametrize(
    "method",
    [
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    ],
)
def test_health_endpoint_rejects_mutating_http_methods(
    client,
    method,
):
    response = client.request(
        method,
        "/api/v1/health",
    )

    assert response.status_code == 405


def test_unknown_api_endpoint_is_not_accessible(client):
    response = client.get("/api/v1/private-admin")

    assert response.status_code == 404


# ==========================================================
# 5. CONFIGURATION SAFETY
# ==========================================================

def test_application_does_not_use_wildcard_cors_by_default():
    assert "*" not in settings.cors_origins


def test_cors_configuration_is_not_empty():
    assert isinstance(settings.cors_origins, list)
    assert len(settings.cors_origins) > 0


def test_database_configuration_is_not_empty():
    assert isinstance(settings.database_url, str)
    assert settings.database_url.strip()


def test_api_does_not_allow_credentials_in_cors_middleware():
    cors_middleware = [
        middleware
        for middleware in app.user_middleware
        if middleware.cls.__name__ == "CORSMiddleware"
    ]

    assert len(cors_middleware) == 1

    options = cors_middleware[0].kwargs

    assert options["allow_credentials"] is False
    
