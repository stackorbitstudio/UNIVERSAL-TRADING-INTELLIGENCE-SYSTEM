
"""Registry for managing UTIS market-data providers."""

from threading import RLock

from app.market_data.providers.base import MarketDataProvider


class ProviderRegistry:
    """Register, retrieve, and manage market-data providers."""

    def __init__(self) -> None:
        self._providers: dict[str, MarketDataProvider] = {}
        self._lock = RLock()

    def register(self, provider: MarketDataProvider) -> None:
        """Register a provider using its unique provider name."""
        name = provider.provider_name.strip().lower()

        if not name:
            raise ValueError("Provider name cannot be empty.")

        with self._lock:
            if name in self._providers:
                raise ValueError(
                    f"Provider '{name}' is already registered."
                )

            self._providers[name] = provider

    def get(self, provider_name: str) -> MarketDataProvider:
        """Return a registered provider by name."""
        name = provider_name.strip().lower()

        with self._lock:
            provider = self._providers.get(name)

        if provider is None:
            raise KeyError(
                f"Market-data provider '{name}' is not registered."
            )

        return provider

    def unregister(self, provider_name: str) -> MarketDataProvider:
        """Remove and return a registered provider."""
        name = provider_name.strip().lower()

        with self._lock:
            provider = self._providers.pop(name, None)

        if provider is None:
            raise KeyError(
                f"Market-data provider '{name}' is not registered."
            )

        return provider

    def list_providers(self) -> dict[str, MarketDataProvider]:
        """Return a copy of all registered providers."""
        with self._lock:
            return dict(self._providers)

    def has_provider(self, provider_name: str) -> bool:
        """Check whether a provider is registered."""
        name = provider_name.strip().lower()

        with self._lock:
            return name in self._providers

    def clear(self) -> list[MarketDataProvider]:
        """Remove and return all registered providers."""
        with self._lock:
            providers = list(self._providers.values())
            self._providers.clear()

        return providers


provider_registry = ProviderRegistry()
                
