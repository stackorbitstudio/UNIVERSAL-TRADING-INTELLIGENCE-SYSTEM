"""Default API rate-limit configurations for exchanges."""

from dataclasses import dataclass

from app.market_data.rate_limiter import (
    AsyncRateLimiter,
    RateLimitConfig,
)


@dataclass(frozen=True)
class ExchangeLimitSettings:
    """Rate-limit settings for one exchange."""

    exchange: str
    max_requests: int
    window_seconds: float


DEFAULT_EXCHANGE_LIMITS = {
    "binance": ExchangeLimitSettings(
        exchange="binance",
        max_requests=10,
        window_seconds=1.0,
    ),
    "coinbase": ExchangeLimitSettings(
        exchange="coinbase",
        max_requests=5,
        window_seconds=1.0,
    ),
    "kraken": ExchangeLimitSettings(
        exchange="kraken",
        max_requests=5,
        window_seconds=1.0,
    ),
}


class ExchangeRateLimitManager:
    """Manage independent rate limiters for exchanges."""

    def __init__(
        self,
        settings: dict[str, ExchangeLimitSettings] | None = None,
    ) -> None:
        self.settings = settings or DEFAULT_EXCHANGE_LIMITS
        self._limiters: dict[str, AsyncRateLimiter] = {}

        for name, config in self.settings.items():
            if name != config.exchange:
                raise ValueError(
                    "Exchange configuration key mismatch."
                )

            self._limiters[name] = AsyncRateLimiter(
                RateLimitConfig(
                    max_requests=config.max_requests,
                    window_seconds=config.window_seconds,
                )
            )

    def get_limiter(self, exchange: str) -> AsyncRateLimiter:
        """Return the limiter for an exchange."""

        name = exchange.strip().lower()

        if name not in self._limiters:
            raise ValueError(
                f"No rate-limit configuration for {name}."
            )

        return self._limiters[name]

    async def acquire(self, exchange: str) -> None:
        """Acquire permission for an exchange API request."""

        await self.get_limiter(exchange).acquire()

    def list_exchanges(self) -> list[str]:
        """Return configured exchange names."""

        return sorted(self._limiters)


exchange_rate_limits = ExchangeRateLimitManager()
