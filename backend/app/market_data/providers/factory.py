
"""Default market-data provider setup."""

from app.market_data.providers.binance import BinanceProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.coinbase import CoinbaseProvider
from app.market_data.providers.coinbase_config import CoinbaseConfig
from app.market_data.providers.kraken import KrakenProvider
from app.market_data.providers.kraken_config import KrakenConfig
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.settings import MarketDataSettings


def register_default_providers(
    registry: ProviderRegistry = provider_registry,
    settings: MarketDataSettings | None = None,
) -> ProviderRegistry:
    """Register all enabled market-data providers."""

    active_settings = settings or MarketDataSettings()

    provider_factories = (
        (
            active_settings.enable_binance,
            "binance",
            BinanceProvider,
            BinanceConfig,
        ),
        (
            active_settings.enable_coinbase,
            "coinbase",
            CoinbaseProvider,
            CoinbaseConfig,
        ),
        (
            active_settings.enable_kraken,
            "kraken",
            KrakenProvider,
            KrakenConfig,
        ),
    )

    for enabled, provider_name, provider_class, config_class in (
        provider_factories
    ):
        if not enabled or registry.has_provider(provider_name):
            continue

        provider = provider_class(config=config_class())
        registry.register(provider)

    return registry
    
