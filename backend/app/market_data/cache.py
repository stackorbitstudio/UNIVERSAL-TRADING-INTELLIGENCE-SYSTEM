"""Redis-backed cache for market data."""

import json
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from redis.asyncio import Redis


class MarketDataCache:
    """Store and retrieve market data using Redis."""

    def __init__(
        self,
        redis_client: Redis,
        prefix: str = "utis:market",
        default_ttl_seconds: int = 30,
    ) -> None:
        if not prefix.strip():
            raise ValueError("Cache prefix cannot be empty.")

        if default_ttl_seconds <= 0:
            raise ValueError("Cache TTL must be positive.")

        self.redis = redis_client
        self.prefix = prefix.strip()
        self.default_ttl_seconds = default_ttl_seconds

    def _key(self, category: str, identifier: str) -> str:
        """Build a namespaced Redis key."""

        clean_category = category.strip().lower()
        clean_identifier = identifier.strip().upper()

        if not clean_category or not clean_identifier:
            raise ValueError(
                "Cache category and identifier are required."
            )

        return (
            f"{self.prefix}:"
            f"{clean_category}:"
            f"{clean_identifier}"
        )

    @staticmethod
    def _serialize(value: Any) -> str:
        """Serialize supported Python values to JSON."""

        def convert(item: Any) -> Any:
            if isinstance(item, Decimal):
                return str(item)

            if isinstance(item, datetime):
                return item.astimezone(timezone.utc).isoformat()

            if hasattr(item, "model_dump"):
                return item.model_dump(mode="json")

            raise TypeError(
                f"Unsupported cache value: {type(item).__name__}"
            )

        return json.dumps(value, default=convert)

    async def set(
        self,
        category: str,
        identifier: str,
        value: Any,
        ttl_seconds: int | None = None,
    ) -> None:
        """Save a value with an expiration time."""

        ttl = (
            self.default_ttl_seconds
            if ttl_seconds is None
            else ttl_seconds
        )

        if ttl <= 0:
            raise ValueError("Cache TTL must be positive.")

        await self.redis.set(
            self._key(category, identifier),
            self._serialize(value),
            ex=ttl,
        )

    async def get(
        self,
        category: str,
        identifier: str,
    ) -> Any | None:
        """Retrieve a cached JSON value."""

        raw = await self.redis.get(
            self._key(category, identifier)
        )

        if raw is None:
            return None

        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")

        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError, UnicodeDecodeError):
            await self.delete(category, identifier)
            return None

    async def delete(
        self,
        category: str,
        identifier: str,
    ) -> None:
        """Delete one cached value."""

        await self.redis.delete(
            self._key(category, identifier)
        )

    async def exists(
        self,
        category: str,
        identifier: str,
    ) -> bool:
        """Check whether a cached value exists."""

        return bool(
            await self.redis.exists(
                self._key(category, identifier)
            )
        )

    async def clear_category(self, category: str) -> int:
        """Delete all cached keys belonging to one category."""

        pattern = (
            f"{self.prefix}:"
            f"{category.strip().lower()}:*"
        )

        deleted = 0

        async for key in self.redis.scan_iter(match=pattern):
            deleted += await self.redis.delete(key)

        return deleted
