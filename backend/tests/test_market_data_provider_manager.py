
"""Tests for market-data provider manager and factory integration."""

import asyncio

import pytest

from app.market_data.providers import factory as factory_module
from app.market_data.providers import manager as manager_module
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.providers.settings import MarketDataSettings


class FakeProvider:
    """Minimal provider used to test manager lifecycle."""

    def __init__(self, name, close_error=None):
        self.provider_name = name
        self.close_error = close_error
        self.close_calls = 0

    async def close(self):
        self.close_calls += 1
        if self.close_error:
            raise self.close_error


def test_manager_uses_environment_settings(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_BINANCE", "true")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_COINBASE", "false")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_KRAKEN", "false")
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "false")

    manager = manager_module.MarketDataProviderManager(
        registry=ProviderRegistry()
    )

    assert manager.settings.enable_binance is True
    assert manager.settings.enable_coinbase is False
    assert manager.settings.enable_kraken is False
    assert manager.settings.enable_twelvedata is False


def test_manager_accepts_explicit_settings(monkeypatch):
    monkeypatch.setenv("UTIS_MARKET_DATA_ENABLE_TWELVEDATA", "true")

    settings = MarketDataSettings(
        enable_binance=True,
        enable_twelvedata=False,
    )
    manager = manager_module.MarketDataProviderManager(
        registry=ProviderRegistry(),
        settings=settings,
    )

    assert manager.settings is settings
    assert manager.settings.enable_twelvedata is False


def test_manager_start_registers_providers_once(monkeypatch):
    registry = ProviderRegistry()
    settings = MarketDataSettings()
    calls = []

    def fake_register_default_providers(registry, settings):
        calls.append(settings)
        registry.register(FakeProvider("binance"))
        return registry

    monkeypatch.setattr(
        manager_module,
        "register_default_providers",
        fake_register_default_providers,
    )

    manager = manager_module.MarketDataProviderManager(
        registry=registry,
        settings=settings,
    )

    manager.start()
    manager.start()

    assert len(calls) == 1
    assert calls[0] is settings
    assert registry.has_provider("binance")


def test_manager_get_provider_starts_manager(monkeypatch):
    registry = ProviderRegistry()
    provider = FakeProvider("binance")

    def fake_register_default_providers(registry, settings):
        registry.register(provider)
        return registry

    monkeypatch.setattr(
        manager_module,
        "register_default_providers",
        fake_register_default_providers,
    )

    manager = manager_module.MarketDataProviderManager(
        registry=registry,
        settings=MarketDataSettings(),
    )

    assert manager.get_provider("binance") is provider


def test_manager_close_closes_all_providers_and_clears_registry():
    async def scenario():
        registry = ProviderRegistry()
        first = FakeProvider("binance")
        second = FakeProvider("coinbase")

        registry.register(first)
        registry.register(second)

        manager = manager_module.MarketDataProviderManager(
            registry=registry,
            settings=MarketDataSettings(),
        )

        await manager.close()

        assert first.close_calls == 1
        assert second.close_calls == 1
        assert registry.list_providers() == {}
        assert manager._started is False

    asyncio.run(scenario())


def test_manager_close_cleans_registry_when_provider_close_fails():
    async def scenario():
        registry = ProviderRegistry()
        failing = FakeProvider(
            "binance",
            close_error=RuntimeError("close failed"),
        )
        healthy = FakeProvider("coinbase")

        registry.register(failing)
        registry.register(healthy)

        manager = manager_module.MarketDataProviderManager(
            registry=registry,
            settings=MarketDataSettings(),
        )

        with pytest.raises(
            RuntimeError,
            match="failed to close",
        ):
            await manager.close()

        assert failing.close_calls == 1
        assert healthy.close_calls == 1
        assert registry.list_providers() == {}
        assert manager._started is False

    asyncio.run(scenario())


def test_factory_registers_only_enabled_providers(monkeypatch):
    registry = ProviderRegistry()
    created = []

    class FakeConfig:
        def __init__(self):
            pass

    class FakeBinance:
        def __init__(self, config):
            self.provider_name = "binance"
            created.append(("binance", config))

    class FakeCoinbase:
        def __init__(self, config):
            self.provider_name = "coinbase"
            created.append(("coinbase", config))

    class FakeKraken:
        def __init__(self, config):
            self.provider_name = "kraken"
            created.append(("kraken", config))

    class FakeTwelveData:
        def __init__(self, config):
            self.provider_name = "twelvedata"
            created.append(("twelvedata", config))

    monkeypatch.setattr(factory_module, "BinanceProvider", FakeBinance)
    monkeypatch.setattr(factory_module, "CoinbaseProvider", FakeCoinbase)
    monkeypatch.setattr(factory_module, "KrakenProvider", FakeKraken)
    monkeypatch.setattr(factory_module, "TwelveDataProvider", FakeTwelveData)

    monkeypatch.setattr(factory_module, "BinanceConfig", FakeConfig)
    monkeypatch.setattr(factory_module, "CoinbaseConfig", FakeConfig)
    monkeypatch.setattr(factory_module, "KrakenConfig", FakeConfig)
    monkeypatch.setattr(factory_module, "TwelveDataConfig", FakeConfig)

    settings = MarketDataSettings(
        enable_binance=True,
        enable_coinbase=False,
        enable_kraken=True,
        enable_twelvedata=False,
    )

    result = factory_module.register_default_providers(
        registry=registry,
        settings=settings,
    )

    assert result is registry
    assert registry.has_provider("binance")
    assert registry.has_provider("kraken")
    assert not registry.has_provider("coinbase")
    assert not registry.has_provider("twelvedata")
    assert [name for name, _ in created] == ["binance", "kraken"]


def test_factory_registers_twelvedata_only_when_enabled(monkeypatch):
    registry = ProviderRegistry()
    created = []

    class FakeConfig:
        pass

    class FakeTwelveData:
        def __init__(self, config):
            self.provider_name = "twelvedata"
            created.append(config)

    monkeypatch.setattr(
        factory_module,
        "TwelveDataProvider",
        FakeTwelveData,
    )
    monkeypatch.setattr(
        factory_module,
        "TwelveDataConfig",
        FakeConfig,
    )

    settings = MarketDataSettings(
        enable_binance=False,
        enable_coinbase=False,
        enable_kraken=False,
        enable_twelvedata=True,
    )

    factory_module.register_default_providers(
        registry=registry,
        settings=settings,
    )

    assert registry.has_provider("twelvedata")
    assert len(created) == 1
    assert isinstance(created[0], FakeConfig)


def test_factory_does_not_duplicate_existing_provider(monkeypatch):
    registry = ProviderRegistry()
    existing = FakeProvider("binance")
    registry.register(existing)

    class UnexpectedProvider:
        def __init__(self, config):
            raise AssertionError("Existing provider must not be recreated")

    class FakeConfig:
        pass

    monkeypatch.setattr(
        factory_module,
        "BinanceProvider",
        UnexpectedProvider,
    )
    monkeypatch.setattr(
        factory_module,
        "BinanceConfig",
        FakeConfig,
    )

    result = factory_module.register_default_providers(
        registry=registry,
        settings=MarketDataSettings(),
    )

    assert result is registry
    assert registry.get("binance") is existing
    
