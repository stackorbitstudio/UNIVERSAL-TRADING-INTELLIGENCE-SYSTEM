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

    # Longest suffixes are checked first to avoid partial matches.
    # This supports common crypto and fiat quote assets.
    COMPACT_QUOTE_ASSETS = (
        "USDT",
        "USDC",
        "BUSD",
        "TUSD",
        "FDUSD",
        "USDP",
        "DAI",
        "BTC",
        "ETH",
        "BNB",
        "USD",
        "EUR",
        "GBP",
        "JPY",
        "AUD",
        "CAD",
        "CHF",
        "NZD",
        "HKD",
        "SGD",
        "CNY",
        "CNH",
        "INR",
        "KRW",
        "TRY",
        "BRL",
        "MXN",
        "ZAR",
        "XAU",
        "XAG",
    )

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

    @classmethod
    def _parse_symbol(cls, symbol: str) -> tuple[str, str]:
        """Parse separated or recognized compact BASEQUOTE symbols."""

        if not isinstance(symbol, str):
            raise ValueError("Symbol must be a string.")

        value = symbol.strip().upper()

        if not value:
            raise ValueError("Symbol cannot be empty.")

        separators_found = [
            separator
            for separator in cls.SEPARATORS
            if separator in value
        ]

        if len(separators_found) > 1:
            raise ValueError(
                "Use exactly one quote separator, "
                "for example BTC/USDT."
            )

        if separators_found:
            separator = separators_found[0]
            parts = value.split(separator)

            if len(parts) != 2 or not all(parts):
                raise ValueError("Invalid market symbol.")

            base, quote = parts

        else:
            # Compact symbols are accepted only when a known quote
            # asset suffix can be identified unambiguously.
            matches = [
                quote
                for quote in cls.COMPACT_QUOTE_ASSETS
                if value.endswith(quote)
                and len(value) > len(quote)
            ]

            if not matches:
                raise ValueError(
                    "Unknown compact symbol. "
                    "Use BASE/QUOTE format, for example EUR/USD."
                )

            longest_length = max(map(len, matches))
            longest_matches = [
                quote
                for quote in matches
                if len(quote) == longest_length
            ]

            if len(longest_matches) != 1:
                raise ValueError(
                    "Ambiguous compact symbol. "
                    "Use BASE/QUOTE format."
                )

            quote = longest_matches[0]
            base = value[:-len(quote)]

        if base == quote:
            raise ValueError(
                "Base and quote assets must differ."
            )

        if any(
            not asset.replace(".", "").isalnum()
            for asset in (base, quote)
        ):
            raise ValueError("Invalid asset identifier.")

        return base, quote

    @classmethod
    def normalize_symbol(cls, symbol: str) -> str:
        """Return a canonical BASE/QUOTE market symbol."""

        base, quote = cls._parse_symbol(symbol)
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
