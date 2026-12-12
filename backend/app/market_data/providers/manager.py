"""Lifecycle manager for market-data providers."""

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.factory import register_default_providers
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.settings import MarketDataSettings


class MarketDataProviderManager:
    """Manage provider registration, access, and shutdown."""

    def __init__(
        self,
        registry: ProviderRegistry = provider_registry,
        settings: MarketDataSettings | None = None,
    ) -> None:
        self.registry = registry
        self.settings = settings or MarketDataSettings()
        self._started = False

    def start(self) -> None:
        """Register configured providers."""
        if self._started:
            return

        register_default_providers(
            registry=self.registry,
            settings=self.settings,
        )
        self._started = True

    def get_provider(self, name: str) -> MarketDataProvider:
        """Return a registered provider."""
        if not self._started:
            self.start()

        return self.registry.get(name)

    async def close(self) -> None:
        """Close all registered providers."""
        providers = self.registry.list_providers()

        for provider in providers.values():
            await provider.close()

        self._started = False
