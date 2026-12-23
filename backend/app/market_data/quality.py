"""Market-data quality validation utilities."""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
)


@dataclass(frozen=True)
class QualityResult:
    """Result of a market-data quality check."""

    is_valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def status(self) -> str:
        return "valid" if self.is_valid else "invalid"


class MarketDataQualityValidator:
    """Validate incoming ticker and candle market data."""

    def __init__(
        self,
        max_ticker_age_seconds: int = 120,
        max_future_seconds: int = 10,
    ) -> None:
        if max_ticker_age_seconds <= 0:
            raise ValueError(
                "Maximum ticker age must be positive."
            )

        if max_future_seconds < 0:
            raise ValueError(
                "Maximum future tolerance cannot be negative."
            )

        self.max_ticker_age_seconds = max_ticker_age_seconds
        self.max_future_seconds = max_future_seconds

    @staticmethod
    def _positive(
        value: Decimal | None,
        field_name: str,
        errors: list[str],
        allow_zero: bool = False,
    ) -> None:
        """Validate a numeric value when it is available."""

        if value is None:
            return

        if not value.is_finite():
            errors.append(f"{field_name} must be finite.")
        elif allow_zero and value < 0:
            errors.append(f"{field_name} cannot be negative.")
        elif not allow_zero and value <= 0:
            errors.append(f"{field_name} must be positive.")

    def validate_ticker(
        self,
        ticker: MarketTickerData,
        now: datetime | None = None,
    ) -> QualityResult:
        """Validate ticker prices, optional quotes, volume, and time."""

        errors: list[str] = []
        warnings: list[str] = []

        current_time = now or datetime.now(timezone.utc)

        if current_time.tzinfo is None:
            raise ValueError(
                "Current time must be timezone-aware."
            )

        observed_at = ticker.observed_at

        if observed_at.tzinfo is None:
            errors.append(
                "Ticker observation time must be timezone-aware."
            )
        else:
            age = (
                current_time.astimezone(timezone.utc)
                - observed_at.astimezone(timezone.utc)
            ).total_seconds()

            if age > self.max_ticker_age_seconds:
                errors.append("Ticker data is stale.")

            if age < -self.max_future_seconds:
                errors.append(
                    "Ticker observation time is in the future."
                )

        self._positive(
            ticker.last_price,
            "Last price",
            errors,
        )
        self._positive(
            ticker.bid_price,
            "Bid price",
            errors,
        )
        self._positive(
            ticker.ask_price,
            "Ask price",
            errors,
        )
        self._positive(
            ticker.volume,
            "Volume",
            errors,
            allow_zero=True,
        )

        bid = ticker.bid_price
        ask = ticker.ask_price
        last = ticker.last_price

        valid_bid = bid is not None and bid.is_finite()
        valid_ask = ask is not None and ask.is_finite()
        valid_last = last.is_finite()

        if valid_bid and valid_ask:
            if bid > ask:
                errors.append(
                    "Bid price cannot exceed ask price."
                )
            elif valid_last and not bid <= last <= ask:
                warnings.append(
                    "Last price is outside the bid-ask spread."
                )

        return QualityResult(
            is_valid=not errors,
            errors=tuple(errors),
            warnings=tuple(warnings),
        )

    def validate_candle(
        self,
        candle: MarketCandleCreate,
    ) -> QualityResult:
        """Validate OHLC prices, volume, and candle timestamps."""

        errors: list[str] = []
        warnings: list[str] = []

        if (
            candle.open_time.tzinfo is None
            or candle.close_time.tzinfo is None
        ):
            errors.append(
                "Candle timestamps must be timezone-aware."
            )
        elif candle.open_time >= candle.close_time:
            errors.append(
                "Candle close time must be after open time."
            )

        price_fields = {
            "Open price": candle.open_price,
            "High price": candle.high_price,
            "Low price": candle.low_price,
            "Close price": candle.close_price,
        }

        for name, value in price_fields.items():
            self._positive(value, name, errors)

        self._positive(
            candle.volume,
            "Volume",
            errors,
            allow_zero=True,
        )

        prices = list(price_fields.values())

        if all(price.is_finite() for price in prices):
            if candle.high_price < max(
                candle.open_price,
                candle.close_price,
                candle.low_price,
            ):
                errors.append(
                    "High price is inconsistent with OHLC values."
                )

            if candle.low_price > min(
                candle.open_price,
                candle.close_price,
                candle.high_price,
            ):
                errors.append(
                    "Low price is inconsistent with OHLC values."
                )

        return QualityResult(
            is_valid=not errors,
            errors=tuple(errors),
            warnings=tuple(warnings),
        )

    def validate_candles(
        self,
        candles: list[MarketCandleCreate],
    ) -> QualityResult:
        """Validate a candle collection and detect duplicates."""

        errors: list[str] = []
        warnings: list[str] = []

        seen: set[tuple[int, datetime]] = set()

        for index, candle in enumerate(candles):
            result = self.validate_candle(candle)

            errors.extend(
                f"Candle {index}: {error}"
                for error in result.errors
            )

            warnings.extend(
                f"Candle {index}: {warning}"
                for warning in result.warnings
            )

            if candle.open_time.tzinfo is not None:
                key = (
                    candle.instrument_id,
                    candle.open_time.astimezone(timezone.utc),
                )

                if key in seen:
                    errors.append(
                        f"Candle {index}: duplicate open time."
                    )

                seen.add(key)

        return QualityResult(
            is_valid=not errors,
            errors=tuple(errors),
            warnings=tuple(warnings),
        )
