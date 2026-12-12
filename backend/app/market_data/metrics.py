"""Metrics for market-data collection operations."""

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class CollectionSnapshot:
    """Read-only snapshot of collection metrics."""

    provider: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    last_success_at: datetime | None
    last_failure_at: datetime | None

    @property
    def success_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0

        return (
            self.successful_requests
            / self.total_requests
            * 100
        )


class MarketDataMetrics:
    """Track collection success and failure counts per provider."""

    def __init__(self) -> None:
        self._metrics: dict[str, dict] = {}

    def _get_provider(self, provider: str) -> dict:
        name = provider.strip().lower()

        if not name:
            raise ValueError("Provider name cannot be empty.")

        if name not in self._metrics:
            self._metrics[name] = {
                "total": 0,
                "success": 0,
                "failed": 0,
                "last_success": None,
                "last_failure": None,
            }

        return self._metrics[name]

    def record_success(self, provider: str) -> None:
        """Record a successful collection request."""

        metrics = self._get_provider(provider)
        now = datetime.now(timezone.utc)

        metrics["total"] += 1
        metrics["success"] += 1
        metrics["last_success"] = now

    def record_failure(self, provider: str) -> None:
        """Record a failed collection request."""

        metrics = self._get_provider(provider)
        now = datetime.now(timezone.utc)

        metrics["total"] += 1
        metrics["failed"] += 1
        metrics["last_failure"] = now

    def snapshot(self, provider: str) -> CollectionSnapshot:
        """Return metrics for one provider."""

        name = provider.strip().lower()
        metrics = self._get_provider(name)

        return CollectionSnapshot(
            provider=name,
            total_requests=metrics["total"],
            successful_requests=metrics["success"],
            failed_requests=metrics["failed"],
            last_success_at=metrics["last_success"],
            last_failure_at=metrics["last_failure"],
        )

    def all_snapshots(self) -> list[CollectionSnapshot]:
        """Return metrics for every tracked provider."""

        return [
            self.snapshot(provider)
            for provider in sorted(self._metrics)
        ]

    def reset(self, provider: str | None = None) -> None:
        """Reset one provider or all collection metrics."""

        if provider is None:
            self._metrics.clear()
            return

        self._metrics.pop(provider.strip().lower(), None)


market_data_metrics = MarketDataMetrics()
