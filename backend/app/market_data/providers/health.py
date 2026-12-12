"""Health status utilities for market-data providers."""

from datetime import datetime, timezone
from typing import Any

from app.market_data.providers.registry import ProviderRegistry


def get_provider_health(
    registry: ProviderRegistry,
) -> dict[str, Any]:
    """Return registered provider availability information."""

    providers = registry.list_providers()

    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "total_providers": len(providers),
        "providers": {
            name: {
                "registered": True,
                "provider": provider.provider_name,
            }
            for name, provider in providers.items()
        },
    }
