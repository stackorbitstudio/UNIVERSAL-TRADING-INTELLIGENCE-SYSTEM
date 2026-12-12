"""Monitor the freshness of collected market data."""

from dataclasses import dataclass
from datetime import datetime, timezone

from app.market_data.schemas import MarketTickerData


@dataclass(frozen=True)
class FreshnessResult:
    """Market-data freshness assessment."""

    is_fresh: bool
    age_seconds: float
    maximum_age_seconds: int
    checked_at: datetime
    observed_at: datetime
    message: str


class MarketDataFreshnessMonitor:
    """Detect stale or future-dated market observations."""

    def __init__(
        self,
        maximum_age_seconds: int = 120,
        future_tolerance_seconds: int = 10,
    ) -> None:
        if maximum_age_seconds <= 0:
            raise ValueError(
                "Maximum age must be greater than zero."
            )

        if future_tolerance_seconds < 0:
            raise ValueError(
                "Future tolerance cannot be negative."
            )

        self.maximum_age_seconds = maximum_age_seconds
        self.future_tolerance_seconds = future_tolerance_seconds

    def check(
        self,
        ticker: MarketTickerData,
        now: datetime | None = None,
    ) -> FreshnessResult:
        """Check whether a ticker observation is recent enough."""

        checked_at = now or datetime.now(timezone.utc)

        if (
            checked_at.tzinfo is None
            or ticker.observed_at.tzinfo is None
        ):
            raise ValueError(
                "Both timestamps must be timezone-aware."
            )

        checked_at = checked_at.astimezone(timezone.utc)
        observed_at = ticker.observed_at.astimezone(timezone.utc)

        age_seconds = (
            checked_at - observed_at
        ).total_seconds()

        if age_seconds < -self.future_tolerance_seconds:
            return FreshnessResult(
                is_fresh=False,
                age_seconds=age_seconds,
                maximum_age_seconds=self.maximum_age_seconds,
                checked_at=checked_at,
                observed_at=observed_at,
                message="Market data timestamp is in the future.",
            )

        if age_seconds > self.maximum_age_seconds:
            return FreshnessResult(
                is_fresh=False,
                age_seconds=age_seconds,
                maximum_age_seconds=self.maximum_age_seconds,
                checked_at=checked_at,
                observed_at=observed_at,
                message="Market data is stale.",
            )

        return FreshnessResult(
            is_fresh=True,
            age_seconds=max(0.0, age_seconds),
            maximum_age_seconds=self.maximum_age_seconds,
            checked_at=checked_at,
            observed_at=observed_at,
            message="Market data is fresh.",
  )
