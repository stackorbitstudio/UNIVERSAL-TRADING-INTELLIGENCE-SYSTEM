
"""Controlled asynchronous retry utility for market-data providers."""

import asyncio
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

from app.market_data.providers.errors import MarketDataProviderError


T = TypeVar("T")


async def retry_provider_request(
    operation: Callable[[], Awaitable[T]],
    *,
    max_attempts: int = 3,
    base_delay_seconds: float = 1.0,
    max_delay_seconds: float = 30.0,
) -> T:
    """
    Retry temporary provider failures with capped exponential backoff.

    max_attempts includes the first request.
    Non-retryable provider errors are raised immediately.
    """

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")

    if base_delay_seconds < 0:
        raise ValueError("base_delay_seconds cannot be negative.")

    if max_delay_seconds < 0:
        raise ValueError("max_delay_seconds cannot be negative.")

    for attempt in range(1, max_attempts + 1):
        try:
            return await operation()

        except MarketDataProviderError as error:
            if not error.retryable or attempt >= max_attempts:
                raise

            exponential_delay = min(
                base_delay_seconds * (2 ** (attempt - 1)),
                max_delay_seconds,
            )

            if error.retry_after_seconds is not None:
                if error.retry_after_seconds < 0:
                    raise ValueError(
                        "retry_after_seconds cannot be negative."
                    )

                delay = min(
                    error.retry_after_seconds,
                    max_delay_seconds,
                )
            else:
                jitter = random.uniform(0.0, 0.25)
                delay = min(
                    exponential_delay + jitter,
                    max_delay_seconds,
                )

            await asyncio.sleep(delay)

    raise RuntimeError("Provider retry loop ended unexpectedly.")
  
