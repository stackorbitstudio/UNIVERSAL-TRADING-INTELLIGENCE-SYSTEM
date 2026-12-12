
"""Validate analysis input data before indicator calculations."""

from dataclasses import dataclass
from datetime import timedelta

from app.analysis.models import AnalysisInput


@dataclass(frozen=True)
class AnalysisValidationResult:
    """Validation outcome for an analysis dataset."""

    is_valid: bool
    candle_count: int
    duplicate_count: int
    invalid_candle_count: int
    gap_count: int
    warnings: tuple[str, ...]
    errors: tuple[str, ...]


class AnalysisDataValidator:
    """Validate candle integrity and chronological consistency."""

    TIMEFRAME_SECONDS = {
        "1m": 60,
        "5m": 300,
        "15m": 900,
        "30m": 1800,
        "1h": 3600,
        "4h": 14400,
        "1d": 86400,
        "1w": 604800,
    }

    def validate(
        self,
        data: AnalysisInput,
    ) -> AnalysisValidationResult:
        """Check candle values, duplicates, and missing intervals."""

        errors: list[str] = []
        warnings: list[str] = []

        candles = data.candles
        seen = set()
        duplicate_count = 0
        invalid_count = 0

        for candle in candles:
            timestamp = candle.timestamp

            if timestamp in seen:
                duplicate_count += 1
                errors.append(
                    f"Duplicate candle timestamp: {timestamp}."
                )
            else:
                seen.add(timestamp)

            if candle.open <= 0 or candle.high <= 0:
                invalid_count += 1
                errors.append(
                    f"Non-positive OHLC price at {timestamp}."
                )
                continue

            if candle.low <= 0 or candle.close <= 0:
                invalid_count += 1
                errors.append(
                    f"Non-positive OHLC price at {timestamp}."
                )
                continue

            if candle.volume < 0:
                invalid_count += 1
                errors.append(
                    f"Negative volume at {timestamp}."
                )

            if candle.high < max(
                candle.open,
                candle.close,
                candle.low,
            ):
                invalid_count += 1
                errors.append(
                    f"Invalid high price at {timestamp}."
                )

            if candle.low > min(
                candle.open,
                candle.close,
                candle.high,
            ):
                invalid_count += 1
                errors.append(
                    f"Invalid low price at {timestamp}."
                )

        interval = self.TIMEFRAME_SECONDS.get(
            data.timeframe.lower()
        )

        if interval is None:
            errors.append(
                f"Unsupported timeframe: {data.timeframe}."
            )
            gap_count = 0
        else:
            gap_count = 0

            for previous, current in zip(
                candles,
                candles[1:],
            ):
                difference = (
                    current.timestamp - previous.timestamp
                )

                if difference > timedelta(seconds=interval):
                    missing = max(
                        1,
                        int(difference.total_seconds() // interval) - 1,
                    )
                    gap_count += missing

            if gap_count:
                warnings.append(
                    f"Detected {gap_count} missing candle intervals."
                )

        if len(candles) < 50:
            warnings.append(
                "Fewer than 50 candles are available for analysis."
            )

        return AnalysisValidationResult(
            is_valid=(
                not errors
                and duplicate_count == 0
                and invalid_count == 0
            ),
            candle_count=len(candles),
            duplicate_count=duplicate_count,
            invalid_candle_count=invalid_count,
            gap_count=gap_count,
            warnings=tuple(warnings),
            errors=tuple(errors),
  )
  
