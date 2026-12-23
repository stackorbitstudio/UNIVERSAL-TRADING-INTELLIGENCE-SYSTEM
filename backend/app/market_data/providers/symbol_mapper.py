"""Exchange-specific market symbol mapping."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MarketSymbol:
    """A normalized symbol and its exchange-specific representation."""

    base_asset: str
    quote_asset: str
    exchange_symbol: str

    @property
    def normalized_symbol(self) -> str:
        """Return the canonical BASE/QUOTE representation."""
        return f"{self.base_asset}/{self.quote_asset}"


class SymbolMapper:
    """Normalize market symbols and map them to provider formats."""

    SEPARATORS = ("/", "-", "_")

    KRAKEN_ALIASES = {
        "BTC": "XBT",
    }

    SUPPORTED_EXCHANGES = {
        "binance",
        "coinbase",
        "kraken",
        "twelvedata",
    }

    def __init__(
        self,
        custom_mappings: dict[str, dict[str, str]] | None = None,
    ) -> None:
        self.custom_mappings = {
            exchange.strip().lower(): {
                symbol.strip().upper(): mapped_symbol.strip()
                for symbol, mapped_symbol in mappings.items()
            }
            for exchange, mappings in (custom_mappings or {}).items()
        }

    @staticmethod
    def _parse_symbol(symbol: str) -> tuple[str, str]:
        """Parse symbols such as BTC/USDT or EUR/USD."""

        if not isinstance(symbol, str):
            raise ValueError("Symbol must be a string.")

        value = symbol.strip().upper()

        if not value:
            raise ValueError("Symbol cannot be empty.")

        separators_found = [
            separator
            for separator in SymbolMapper.SEPARATORS
            if separator in value
        ]

        if len(separators_found) != 1:
            raise ValueError(
                "Use exactly one quote separator, "
                "for example BTC/USDT."
            )

        separator = separators_found[0]
        parts = value.split(separator)

        if len(parts) != 2 or not all(parts):
            raise ValueError("Invalid market symbol.")

        base, quote = parts

        if base == quote:
            raise ValueError("Base and quote assets must differ.")

        if any(
            not asset.replace(".", "").isalnum()
            for asset in (base, quote)
        ):
            raise ValueError("Invalid asset identifier.")

        return base, quote

    @staticmethod
    def normalize_symbol(symbol: str) -> str:
        """Return a canonical BASE/QUOTE market symbol."""

        base, quote = SymbolMapper._parse_symbol(symbol)
        return f"{base}/{quote}"

    def map_symbol(
        self,
        exchange: str,
        symbol: str,
    ) -> MarketSymbol:
        """Map a normalized symbol to a provider-specific format."""

        if not isinstance(exchange, str):
            raise ValueError("Exchange must be a string.")

        exchange_name = exchange.strip().lower()

        if exchange_name not in self.SUPPORTED_EXCHANGES:
            raise ValueError("Unsupported exchange.")

        base, quote = self._parse_symbol(symbol)
        normalized = f"{base}/{quote}"

        custom = self.custom_mappings.get(exchange_name, {})

        if normalized in custom:
            exchange_symbol = custom[normalized]

        elif exchange_name == "coinbase":
            exchange_symbol = f"{base}-{quote}"

        elif exchange_name == "kraken":
            mapped_base = self.KRAKEN_ALIASES.get(base, base)
            mapped_quote = self.KRAKEN_ALIASES.get(quote, quote)
            exchange_symbol = f"{mapped_base}{mapped_quote}"

        elif exchange_name == "twelvedata":
            exchange_symbol = f"{base}/{quote}"

        else:
            exchange_symbol = f"{base}{quote}"

        if (
            not isinstance(exchange_symbol, str)
            or not exchange_symbol.strip()
        ):
            raise ValueError(
                "Mapped exchange symbol cannot be empty."
            )

        return MarketSymbol(
            base_asset=base,
            quote_asset=quote,
            exchange_symbol=exchange_symbol,
        )
