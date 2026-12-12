"""Async rate limiter for exchange API requests."""

import asyncio
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class RateLimitConfig:
    """Requests-per-window configuration."""

    max_requests: int = 10
    window_seconds: float = 1.0

    def __post_init__(self) -> None:
        if self.max_requests < 1:
            raise ValueError(
                "Maximum requests must be at least one."
            )

        if self.window_seconds <= 0:
            raise ValueError(
                "Window duration must be positive."
            )


class AsyncRateLimiter:
    """Limit concurrent callers to a configured request rate."""

    def __init__(
        self,
        config: RateLimitConfig | None = None,
    ) -> None:
        self.config = config or RateLimitConfig()
        self._timestamps: list[float] = []
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Wait until another request can safely proceed."""

        while True:
            async with self._lock:
                now = time.monotonic()
                window_start = now - self.config.window_seconds

                self._timestamps = [
                    timestamp
                    for timestamp in self._timestamps
                    if timestamp > window_start
                ]

                if len(self._timestamps) < self.config.max_requests:
                    self._timestamps.append(now)
                    return

                wait_seconds = (
                    self._timestamps[0]
                    + self.config.window_seconds
                    - now
                )

            await asyncio.sleep(max(wait_seconds, 0.001))

    async def __aenter__(self) -> "AsyncRateLimiter":
        await self.acquire()
        return self

    async def __aexit__(
        self,
        exc_type: object,
        exc_value: object,
        traceback: object,
    ) -> None:
        return None

    def reset(self) -> None:
        """Clear recorded request timestamps."""

        self._timestamps.clear()
