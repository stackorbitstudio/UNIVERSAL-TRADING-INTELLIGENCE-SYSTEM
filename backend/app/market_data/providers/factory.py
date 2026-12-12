
"""Default market-data provider setup."""

from app.market_data.providers.binance import BinanceProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.settings import MarketDataSettings


def register_default_providers(
    registry: ProviderRegistry = provider_registry,
    settings: MarketDataSettings | None = None,
) -> ProviderRegistry:
    """Register enabled market-data providers."""

    active_settings = settings or MarketDataSettings()

    if active_settings.enable_binance:
        if not registry.has_provider("binance"):
            provider = BinanceProvider(
                config=BinanceConfig()
            )
            registry.register(provider)

    return registry
            
