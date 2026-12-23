
"""Tests for environment-backed market-data provider settings."""

import pytest

from app.market_data.providers.registry import ProviderRegistry
from app.market_data.providers.settings import MarketDataSettings


def test_default_settings_enable_only_binance(monkeypatch):
    monkeypatch.delenv("UTIS_MARKET_DATA_ENABLE_BINANCE", raising=False)
    monkeypatch.delenv("UTIS_MARKET_DATA_ENABLE_COINBASE", raising=False)
    monkeypatch.delenv("UTIS_MARKET_DATA_ENABLE_KRAKEN", raising=False)
    monkeypatch.delenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", raising=False)

    settings = MarketDataSettings.from_environment()

    assert settings.enable_binance is True
    assert settings.enable_coinbase is False
    assert settings.enable_kraken is False
    assert settings.enable_twelvedata is False


@pytest.mark.parametrize("value", ["true", "TRUE", "1", "yes", "on"])
def test_environment_enables_twelvedata(monkeypatch, value):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", value)

    settings = MarketDataSettings.from_environment()

    assert settings.enable_twelvedata is True


@pytest.mark.parametrize("value", ["false", "FALSE", "0", "no", "off"])
def test_environment_disables_twelvedata(monkeypatch, value):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", value)

    settings = MarketDataSettings.from_environment()

    assert settings.enable_twelvedata is False


def test_environment_rejects_invalid_boolean(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "sometimes")

    with pytest.raises(ValueError, match="must be true or false"):
        MarketDataSettings.from_environment()


def test_environment_can_disable_binance(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_BINANCE", "false")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_COINBASE", "true")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_KRAKEN", "false")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "false")

    settings = MarketDataSettings.from_environment()

    assert settings.enable_binance is False
    assert settings.enable_coinbase is True


def test_environment_can_enable_multiple_providers(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_BINANCE", "true")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_COINBASE", "true")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_KRAKEN", "true")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "true")

    settings = MarketDataSettings.from_environment()

    assert settings.enable_binance is True
    assert settings.enable_coinbase is True
    assert settings.enable_kraken is True
    assert settings.enable_twelvedata is True


def test_settings_require_at_least_one_provider():
    with pytest.raises(
        ValueError,
        match="At least one market-data provider",
    ):
        MarketDataSettings(
            enable_binance=False,
            enable_coinbase=False,
            enable_kraken=False,
            enable_twelvedata=False,
        )


def test_explicit_settings_override_environment(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "true")

    settings = MarketDataSettings(
        enable_binance=True,
        enable_twelvedata=False,
    )

    assert settings.enable_twelvedata is False


def test_empty_registry_is_supported():
    registry = ProviderRegistry()

    assert registry.list_providers() == {}
    
