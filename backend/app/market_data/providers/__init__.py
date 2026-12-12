"""Market-data provider infrastructure."""

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.binance import BinanceProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.errors import (
    MarketDataProviderError,
    ProviderAuthenticationError,
    ProviderConnectionError,
    ProviderErrorCode,
    ProviderInvalidResponseError,
    ProviderRateLimitError,
    ProviderServiceUnavailableError,
)
from app.market_data.providers.factory import register_default_providers
from app.market_data.providers.health import get_provider_health
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_errors import raise_for_provider_response
from app.market_data.providers.http_request import get_json
from app.market_data.providers.manager import MarketDataProviderManager
from app.market_data.providers.registry import (
    ProviderRegistry,
    provider_registry,
)
from app.market_data.providers.retry import retry_provider_request
from app.market_data.providers.settings import MarketDataSettings

__all__ = [
    "MarketDataProvider",
    "BinanceProvider",
    "BinanceConfig",
    "MarketDataProviderError",
    "ProviderAuthenticationError",
    "ProviderConnectionError",
    "ProviderErrorCode",
    "ProviderInvalidResponseError",
    "ProviderRateLimitError",
    "ProviderServiceUnavailableError",
    "ProviderRegistry",
    "provider_registry",
    "register_default_providers",
    "MarketDataSettings",
    "MarketDataProviderManager",
    "get_provider_health",
    "create_http_client",
    "raise_for_provider_response",
    "get_json",
    "retry_provider_request",
]
