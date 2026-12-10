
from redis.asyncio import Redis, from_url

from app.core.config import settings


# Create Redis connection
redis_client: Redis = from_url(
    settings.redis_url,
    decode_responses=True,
)


async def get_redis() -> Redis:
    """Provide Redis client."""
    return redis_client


async def close_redis_connection() -> None:
    """Close Redis connection safely."""
    await redis_client.aclose()
  
