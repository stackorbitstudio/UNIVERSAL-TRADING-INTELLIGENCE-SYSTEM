
"""Core data models for technical market analysis."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class AnalysisStatus(str, Enum):
    """Possible analysis execution states."""

    SUCCESS = "success"
    INSUFFICIENT_DATA = "insufficient_data"
    INVALID_DATA = "invalid_data"
    FAILED = "failed"


@dataclass(frozen=True)
class OHLCV:
    """One normalized open-high-low-close-volume candle."""

    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("Candle timestamp must be timezone-aware.")

        if self.open <= 0 or self.high <= 0:
            raise ValueError("Candle prices must be positive.")

        if self.low <= 0 or self.close <= 0:
            raise ValueError("Candle prices must be positive.")

        if self.volume < 0:
            raise ValueError("Candle volume cannot be negative.")

        if self.high < max(self.open, self.close, self.low):
            raise ValueError("Candle high is invalid.")

        if self.low > min(self.open, self.close, self.high):
            raise ValueError("Candle low is invalid.")


@dataclass(frozen=True)
class AnalysisInput:
    """Input dataset for one instrument and timeframe."""

    instrument_id: str
    symbol: str
    market: str
    timeframe: str
    candles: tuple[OHLCV, ...]

    def __post_init__(self) -> None:
        if not self.instrument_id.strip():
            raise ValueError("Instrument ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not self.market.strip():
            raise ValueError("Market cannot be empty.")

        if not self.timeframe.strip():
            raise ValueError("Timeframe cannot be empty.")

        if not self.candles:
            raise ValueError("Analysis input requires candles.")

        timestamps = [
            candle.timestamp for candle in self.candles
        ]

        if timestamps != sorted(timestamps):
            raise ValueError("Candles must be chronologically ordered.")

        if len(timestamps) != len(set(timestamps)):
            raise ValueError("Duplicate candle timestamps detected.")

    # Sequence behaviour, so indicators that expect a list of candles
    # also work when the engine passes an AnalysisInput.
    def __len__(self) -> int:
        return len(self.candles)

    def __getitem__(self, index):
        return self.candles[index]

    def __iter__(self):
        return iter(self.candles)


@dataclass(frozen=True)
class IndicatorValue:
    """One calculated technical indicator value."""

    name: str
    value: Decimal
    timestamp: datetime
    parameters: tuple[tuple[str, str], ...] = ()
    metadata: dict | None = None


@dataclass(frozen=True)
class AnalysisResult:
    """Result returned by an analysis operation."""

    instrument_id: str
    symbol: str
    market: str
    timeframe: str
    status: AnalysisStatus
    calculated_at: datetime
    indicators: tuple[IndicatorValue, ...] = ()
    warnings: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
