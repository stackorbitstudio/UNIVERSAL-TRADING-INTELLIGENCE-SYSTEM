"""Detect missing intervals in historical market candles."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.market_data.schemas import MarketCandleCreate


@dataclass(frozen=True)
class CandleGap:
    """A missing candle interval."""

    instrument_id: int
    timeframe: str
    expected_open_time: datetime
    expected_close_time: datetime


@dataclass(frozen=True)
class GapDetectionResult:
    """Summary of detected candle gaps."""

    total_candles: int
    total_gaps: int
    gaps: tuple[CandleGap, ...]

    @property
    def has_gaps(self) -> bool:
        return self.total_gaps > 0


class CandleGapDetector:
    """Find missing candle intervals in chronological data."""

    TIMEFRAME_DURATIONS = {
        "1m": timedelta(minutes=1),
        "5m": timedelta(minutes=5),
        "15m": timedelta(minutes=15),
        "30m": timedelta(minutes=30),
        "1h": timedelta(hours=1),
        "4h": timedelta(hours=4),
        "1d": timedelta(days=1),
        "1w": timedelta(weeks=1),
    }

    @classmethod
    def _duration(cls, timeframe: object) -> timedelta:
        """Resolve the duration of an internal timeframe."""

        value = getattr(timeframe, "value", str(timeframe))

        if value not in cls.TIMEFRAME_DURATIONS:
            raise ValueError(
                f"Unsupported timeframe: {value}"
            )

        return cls.TIMEFRAME_DURATIONS[value]

    def detect(
        self,
        candles: list[MarketCandleCreate],
    ) -> GapDetectionResult:
        """Detect missing intervals between consecutive candles."""

        if not candles:
            return GapDetectionResult(
                total_candles=0,
                total_gaps=0,
                gaps=(),
            )

        instrument_ids = {
            candle.instrument_id for candle in candles
        }

        timeframes = {
            candle.timeframe for candle in candles
        }

        if len(instrument_ids) != 1:
            raise ValueError(
                "All candles must belong to one instrument."
            )

        if len(timeframes) != 1:
            raise ValueError(
                "All candles must use one timeframe."
            )

        ordered = sorted(
            candles,
            key=lambda candle: candle.open_time,
        )

        instrument_id = ordered[0].instrument_id
        timeframe = ordered[0].timeframe
        duration = self._duration(timeframe)

        for candle in ordered:
            if (
                candle.open_time.tzinfo is None
                or candle.close_time.tzinfo is None
            ):
                raise ValueError(
                    "Candle timestamps must be timezone-aware."
                )

        gaps: list[CandleGap] = []
        seen: set[datetime] = set()

        for previous, current in zip(
            ordered,
            ordered[1:],
        ):
            previous_open = previous.open_time.astimezone(
                timezone.utc
            )
            current_open = current.open_time.astimezone(
                timezone.utc
            )

            if current_open in seen:
                raise ValueError(
                    "Duplicate candle opening timestamp detected."
                )

            seen.add(previous_open)

            expected_open = previous_open + duration

            if current_open <= expected_open:
                continue

            missing_open = expected_open

            while missing_open < current_open:
                gaps.append(
                    CandleGap(
                        instrument_id=instrument_id,
                        timeframe=timeframe.value,
                        expected_open_time=missing_open,
                        expected_close_time=(
                            missing_open + duration
                        ),
                    )
                )

                missing_open += duration

        return GapDetectionResult(
            total_candles=len(ordered),
            total_gaps=len(gaps),
            gaps=tuple(gaps),
      )
