"""Default market-data provider setup."""

from app.market_data.providers.binance import BinanceProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)


def register_default_providers(
    registry: ProviderRegistry = provider_registry,
) -> ProviderRegistry:
    """Register the default supported market-data providers."""

    if not registry.has_provider("binance"):
        registry.register(
            "binance",
            BinanceProvider(config=BinanceConfig()),
        )

    return registry
