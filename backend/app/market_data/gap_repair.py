
"""Plan requests to repair missing historical candle intervals."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.market_data.schemas import Timeframe


@dataclass(frozen=True)
class GapRepairWindow:
    """A time range that needs historical candle repair."""

    start_time: datetime
    end_time: datetime


class HistoricalGapRepairPlanner:
    """Create bounded repair windows from missing candle intervals."""

    TIMEFRAME_SECONDS = {
        Timeframe.M1: 60,
        Timeframe.M5: 300,
        Timeframe.M15: 900,
        Timeframe.M30: 1800,
        Timeframe.H1: 3600,
        Timeframe.H4: 14400,
        Timeframe.D1: 86400,
        Timeframe.W1: 604800,
    }

    def plan(
        self,
        missing_open_times: list[datetime],
        timeframe: Timeframe,
    ) -> list[GapRepairWindow]:
        """Group consecutive missing candles into repair windows."""

        interval = self.TIMEFRAME_SECONDS.get(timeframe)

        if interval is None:
            raise ValueError("Unsupported timeframe.")

        if not missing_open_times:
            return []

        normalized: list[datetime] = []

        for timestamp in missing_open_times:
            if timestamp.tzinfo is None:
                raise ValueError(
                    "Missing candle timestamps must be timezone-aware."
                )

            normalized.append(
                timestamp.astimezone(timezone.utc)
            )

        ordered = sorted(set(normalized))

        windows: list[GapRepairWindow] = []
        group_start = ordered[0]
        previous = ordered[0]

        for current in ordered[1:]:
            difference = current - previous

            if difference == timedelta(seconds=interval):
                previous = current
                continue

            windows.append(
                GapRepairWindow(
                    start_time=group_start,
                    end_time=previous + timedelta(seconds=interval),
                )
            )

            group_start = current
            previous = current

        windows.append(
            GapRepairWindow(
                start_time=group_start,
                end_time=previous + timedelta(seconds=interval),
            )
        )

        return windows
      
