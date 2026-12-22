
"""Tests for configurable default market-data provider registration."""

import asyncio

from app.market_data.providers.factory import register_default_providers
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.providers.settings import MarketDataSettings


def close_registry(registry: ProviderRegistry) -> None:
    """Close all registered providers and release their resources."""

    async def close_all() -> None:
        providers = registry.list_providers().values()
        await asyncio.gather(
            *(provider.close() for provider in providers)
        )

    asyncio.run(close_all())


def test_default_settings_register_only_binance():
    registry = ProviderRegistry()

    try:
        register_default_providers(registry=registry)

        assert set(registry.list_providers()) == {"binance"}
    finally:
        close_registry(registry)


def test_all_enabled_providers_are_registered():
    registry = ProviderRegistry()
    settings = MarketDataSettings(
        enable_binance=True,
        enable_coinbase=True,
        enable_kraken=True,
    )

    try:
        register_default_providers(
            registry=registry,
            settings=settings,
        )

        assert set(registry.list_providers()) == {
            "binance",
            "coinbase",
            "kraken",
        }
    finally:
        close_registry(registry)


def test_only_selected_providers_are_registered():
    registry = ProviderRegistry()
    settings = MarketDataSettings(
        enable_binance=False,
        enable_coinbase=True,
        enable_kraken=True,
    )

    try:
        register_default_providers(
            registry=registry,
            settings=settings,
        )

        assert set(registry.list_providers()) == {
            "coinbase",
            "kraken",
        }
    finally:
        close_registry(registry)


def test_existing_provider_is_not_registered_twice():
    registry = ProviderRegistry()

    class ExistingProvider:
        provider_name = "binance"

        async def close(self):
            return None

    existing = ExistingProvider()
    registry.register(existing)

    result = register_default_providers(
        registry=registry,
        settings=MarketDataSettings(),
    )

    assert result is registry
    assert registry.get("binance") is existing
    assert set(registry.list_providers()) == {"binance"}


def test_no_enabled_provider_is_rejected():
    try:
        MarketDataSettings(
            enable_binance=False,
            enable_coinbase=False,
            enable_kraken=False,
        )
    except ValueError as exc:
        assert "At least one market-data provider" in str(exc)
    else:
        raise AssertionError(
            "Settings must reject configurations with no enabled providers."
        )
        
