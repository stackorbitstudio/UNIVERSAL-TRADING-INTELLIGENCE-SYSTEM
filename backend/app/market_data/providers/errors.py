
"""Standardized exceptions for market-data providers."""

from enum import Enum


class ProviderErrorCode(str, Enum):
    CONNECTION_ERROR = "connection_error"
    AUTHENTICATION_ERROR = "authentication_error"
    RATE_LIMITED = "rate_limited"
    INVALID_RESPONSE = "invalid_response"
    SYMBOL_NOT_FOUND = "symbol_not_found"
    UNSUPPORTED_TIMEFRAME = "unsupported_timeframe"
    SERVICE_UNAVAILABLE = "service_unavailable"
    REQUEST_ERROR = "request_error"


class MarketDataProviderError(Exception):
    """Base exception raised by market-data providers."""

    def __init__(
        self,
        provider_name: str,
        message: str,
        code: ProviderErrorCode = ProviderErrorCode.REQUEST_ERROR,
        retryable: bool = False,
        retry_after_seconds: float | None = None,
    ) -> None:
        self.provider_name = provider_name
        self.message = message
        self.code = code
        self.retryable = retryable
        self.retry_after_seconds = retry_after_seconds

        super().__init__(
            f"{provider_name}: {code.value}: {message}"
        )


class ProviderConnectionError(MarketDataProviderError):
    """Raised when a provider cannot be reached."""

    def __init__(self, provider_name: str, message: str) -> None:
        super().__init__(
            provider_name=provider_name,
            message=message,
            code=ProviderErrorCode.CONNECTION_ERROR,
            retryable=True,
        )


class ProviderRateLimitError(MarketDataProviderError):
    """Raised when a provider rate limit is reached."""

    def __init__(
        self,
        provider_name: str,
        retry_after_seconds: float | None = None,
    ) -> None:
        super().__init__(
            provider_name=provider_name,
            message="Provider rate limit exceeded.",
            code=ProviderErrorCode.RATE_LIMITED,
            retryable=True,
            retry_after_seconds=retry_after_seconds,
        )


class ProviderAuthenticationError(MarketDataProviderError):
    """Raised when provider credentials are rejected."""

    def __init__(self, provider_name: str) -> None:
        super().__init__(
            provider_name=provider_name,
            message="Provider authentication failed.",
            code=ProviderErrorCode.AUTHENTICATION_ERROR,
            retryable=False,
        )


class ProviderInvalidResponseError(MarketDataProviderError):
    """Raised when provider data cannot be validated."""

    def __init__(self, provider_name: str, message: str) -> None:
        super().__init__(
            provider_name=provider_name,
            message=message,
            code=ProviderErrorCode.INVALID_RESPONSE,
            retryable=False,
        )


class ProviderServiceUnavailableError(MarketDataProviderError):
    """Raised when a provider service is temporarily unavailable."""

    def __init__(self, provider_name: str, message: str) -> None:
        super().__init__(
            provider_name=provider_name,
            message=message,
            code=ProviderErrorCode.SERVICE_UNAVAILABLE,
            retryable=True,
    )
  
