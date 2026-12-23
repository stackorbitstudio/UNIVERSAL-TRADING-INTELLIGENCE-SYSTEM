
"""Environment-backed market-data provider settings."""

from dataclasses import dataclass
import os


def _env_bool(name: str, default: bool) -> bool:
    """Read a strict boolean environment setting."""
    value = os.getenv(name)

    if value is None:
        return default

    normalized = value.strip().lower()

    if normalized in {"1", "true", "yes", "on"}:
        return True

    if normalized in {"0", "false", "no", "off"}:
        return False

    raise ValueError(
        f"{name} must be true or false."
    )


@dataclass(frozen=True)
class MarketDataSettings:
    """Configuration for enabled market-data providers."""

    enable_binance: bool = True
    enable_coinbase: bool = False
    enable_kraken: bool = False
    enable_twelvedata: bool = False

    def __post_init__(self) -> None:
        """Validate provider configuration."""

        if not any(
            (
                self.enable_binance,
                self.enable_coinbase,
                self.enable_kraken,
                self.enable_twelvedata,
            )
        ):
            raise ValueError(
                "At least one market-data provider must be enabled."
            )

    @classmethod
    def from_environment(cls) -> "MarketDataSettings":
        """Build provider settings from environment variables."""

        return cls(
            enable_binance=_env_bool(
                "UTIS_MARKET_DATA_ENABLE_BINANCE",
                True,
            ),
            enable_coinbase=_env_bool(
                "UTIS_MARKET_DATA_ENABLE_COINBASE",
                False,
            ),
            enable_kraken=_env_bool(
                "UTIS_MARKET_DATA_ENABLE_KRAKEN",
                False,
            ),
            enable_twelvedata=_env_bool(
                "UTIS_MARKET_DATA_ENABLE_TWELVEDATA",
                False,
            ),
        )
        
