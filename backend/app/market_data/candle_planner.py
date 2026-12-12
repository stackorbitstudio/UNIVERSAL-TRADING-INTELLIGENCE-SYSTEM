"""Plan historical candle requests within provider limits."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.market_data.schemas import Timeframe


@dataclass(frozen=True)
class CandleRequestWindow:
    """A bounded historical candle request window."""

    start_time: datetime
    end_time: datetime
    limit: int


class CandleRequestPlanner:
    """Split historical data requests into manageable windows."""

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
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        max_candles_per_request: int,
    ) -> list[CandleRequestWindow]:
        """Create sequential windows covering the requested period."""

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError(
                "Request timestamps must be timezone-aware."
            )

        if start_time >= end_time:
            raise ValueError(
                "Start time must be before end time."
            )

        if max_candles_per_request < 1:
            raise ValueError(
                "Maximum candles must be at least one."
            )

        timeframe_seconds = self.TIMEFRAME_SECONDS.get(timeframe)

        if timeframe_seconds is None:
            raise ValueError("Unsupported timeframe.")

        start = start_time.astimezone(timezone.utc)
        end = end_time.astimezone(timezone.utc)

        window_duration = timedelta(
            seconds=(
                timeframe_seconds * max_candles_per_request
            )
        )

        windows: list[CandleRequestWindow] = []
        cursor = start

        while cursor < end:
            window_end = min(
                cursor + window_duration,
                end,
            )

            windows.append(
                CandleRequestWindow(
                    start_time=cursor,
                    end_time=window_end,
                    limit=max_candles_per_request,
                )
            )

            cursor = window_end

        return windows
