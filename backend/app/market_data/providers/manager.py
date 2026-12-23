
"""Lifecycle manager for market-data providers."""

import asyncio

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.factory import register_default_providers
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.settings import MarketDataSettings


class MarketDataProviderManager:
    """Manage provider registration and resource lifecycle."""

    def __init__(
        self,
        registry: ProviderRegistry = provider_registry,
        settings: MarketDataSettings | None = None,
    ) -> None:
        self.registry = registry
        self.settings = (
            settings
            if settings is not None
            else MarketDataSettings.from_environment()
        )
        self._started = False

    def start(self) -> None:
        """Register enabled providers once."""

        if self._started:
            return

        register_default_providers(
            registry=self.registry,
            settings=self.settings,
        )
        self._started = True

    def get_provider(self, name: str) -> MarketDataProvider:
        """Get a registered provider, starting the manager if needed."""

        if not self._started:
            self.start()

        return self.registry.get(name)

    async def close(self) -> None:
        """Close and remove all registered providers."""

        providers = list(self.registry.list_providers().values())

        try:
            results = await asyncio.gather(
                *(provider.close() for provider in providers),
                return_exceptions=True,
            )

            errors = [
                result
                for result in results
                if isinstance(result, BaseException)
            ]

            if errors:
                raise RuntimeError(
                    f"{len(errors)} market-data provider(s) "
                    "failed to close."
                ) from errors[0]

        finally:
            self.registry.clear()
            self._started = False
