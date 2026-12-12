"""Track the operational status of market-data providers."""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class ProviderStatus(str, Enum):
    UNKNOWN = "unknown"
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ProviderStatusSnapshot:
    """Read-only provider status information."""

    provider: str
    status: ProviderStatus
    checked_at: datetime
    last_success_at: datetime | None
    last_error: str | None
    consecutive_failures: int


class ProviderStatusMonitor:
    """Monitor provider availability using collection outcomes."""

    def __init__(
        self,
        degraded_failure_threshold: int = 2,
        unavailable_failure_threshold: int = 5,
    ) -> None:
        if degraded_failure_threshold < 1:
            raise ValueError(
                "Degraded threshold must be positive."
            )

        if unavailable_failure_threshold <= degraded_failure_threshold:
            raise ValueError(
                "Unavailable threshold must exceed degraded threshold."
            )

        self.degraded_failure_threshold = (
            degraded_failure_threshold
        )
        self.unavailable_failure_threshold = (
            unavailable_failure_threshold
        )

        self._providers: dict[str, dict] = {}

    def _get_provider(self, provider: str) -> dict:
        name = provider.strip().lower()

        if not name:
            raise ValueError("Provider name cannot be empty.")

        if name not in self._providers:
            self._providers[name] = {
                "status": ProviderStatus.UNKNOWN,
                "checked_at": datetime.now(timezone.utc),
                "last_success_at": None,
                "last_error": None,
                "consecutive_failures": 0,
            }

        return self._providers[name]

    def record_success(self, provider: str) -> None:
        """Mark a successful provider request."""

        data = self._get_provider(provider)

        data["status"] = ProviderStatus.HEALTHY
        data["checked_at"] = datetime.now(timezone.utc)
        data["last_success_at"] = data["checked_at"]
        data["last_error"] = None
        data["consecutive_failures"] = 0

    def record_failure(
        self,
        provider: str,
        error: str,
    ) -> None:
        """Record a failed provider request."""

        data = self._get_provider(provider)

        data["checked_at"] = datetime.now(timezone.utc)
        data["last_error"] = error[:500]
        data["consecutive_failures"] += 1

        failures = data["consecutive_failures"]

        if failures >= self.unavailable_failure_threshold:
            data["status"] = ProviderStatus.UNAVAILABLE

        elif failures >= self.degraded_failure_threshold:
            data["status"] = ProviderStatus.DEGRADED

        else:
            data["status"] = ProviderStatus.HEALTHY

    def snapshot(
        self,
        provider: str,
    ) -> ProviderStatusSnapshot:
        """Return the latest status of one provider."""

        name = provider.strip().lower()
        data = self._get_provider(name)

        return ProviderStatusSnapshot(
            provider=name,
            status=data["status"],
            checked_at=data["checked_at"],
            last_success_at=data["last_success_at"],
            last_error=data["last_error"],
            consecutive_failures=data["consecutive_failures"],
        )

    def all_snapshots(self) -> list[ProviderStatusSnapshot]:
        """Return status snapshots for all tracked providers."""

        return [
            self.snapshot(name)
            for name in sorted(self._providers)
        ]


provider_status_monitor = ProviderStatusMonitor()
