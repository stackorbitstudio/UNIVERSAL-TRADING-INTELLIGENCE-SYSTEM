from redis.asyncio import Redis, from_url

from app.core.config import settings


# Create one shared asynchronous Redis client.
redis_client: Redis = from_url(
    settings.redis_url,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5,
    health_check_interval=30,
    retry_on_timeout=True,
)


async def get_redis() -> Redis:
    """Provide the shared Redis client."""
    return redis_client


async def close_redis_connection() -> None:
    """Close the shared Redis client safely."""
    if redis_client:
        await redis_client.aclose()
