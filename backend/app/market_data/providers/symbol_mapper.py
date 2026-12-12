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
        return f"{self.base_asset}/{self.quote_asset}"


class SymbolMapper:
    """Convert normalized market symbols into exchange symbols."""

    SEPARATORS = ("/", "-", "_")

    KRAKEN_ALIASES = {
        "BTC": "XBT",
    }

    def __init__(
        self,
        custom_mappings: dict[str, dict[str, str]] | None = None,
    ) -> None:
        self.custom_mappings = custom_mappings or {}

    @staticmethod
    def _parse_symbol(symbol: str) -> tuple[str, str]:
        """Parse symbols such as BTC/USDT or BTC-USDT."""

        value = symbol.strip().upper()

        if not value:
            raise ValueError("Symbol cannot be empty.")

        for separator in SymbolMapper.SEPARATORS:
            if separator in value:
                parts = value.split(separator)

                if len(parts) != 2 or not all(parts):
                    raise ValueError("Invalid market symbol.")

                return parts[0], parts[1]

        raise ValueError(
            "Use an explicit quote separator, for example BTC/USDT."
        )

    def map_symbol(
        self,
        exchange: str,
        symbol: str,
    ) -> MarketSymbol:
        """Map a normalized symbol for a supported exchange."""

        exchange_name = exchange.strip().lower()

        if exchange_name not in {
            "binance",
            "coinbase",
            "kraken",
        }:
            raise ValueError("Unsupported exchange.")

        base, quote = self._parse_symbol(symbol)

        custom = self.custom_mappings.get(exchange_name, {})
        normalized = f"{base}/{quote}"

        if normalized in custom:
            exchange_symbol = custom[normalized]
        elif exchange_name == "coinbase":
            exchange_symbol = f"{base}-{quote}"
        elif exchange_name == "kraken":
            mapped_base = self.KRAKEN_ALIASES.get(base, base)
            mapped_quote = self.KRAKEN_ALIASES.get(quote, quote)
            exchange_symbol = f"{mapped_base}{mapped_quote}"
        else:
            exchange_symbol = f"{base}{quote}"

        if not exchange_symbol.strip():
            raise ValueError("Mapped exchange symbol cannot be empty.")

        return MarketSymbol(
            base_asset=base,
            quote_asset=quote,
            exchange_symbol=exchange_symbol,
  )
