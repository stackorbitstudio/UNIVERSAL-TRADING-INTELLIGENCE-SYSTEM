
import httpx

from app.market_data.providers.errors import (
    MarketDataProviderError,
    ProviderAuthenticationError,
    ProviderErrorCode,
    ProviderRateLimitError,
    ProviderServiceUnavailableError,
)


def raise_for_provider_response(
    response: httpx.Response,
    provider_name: str,
) -> None:
    """
    Convert HTTP error responses into standardized provider errors.
    """

    try:
        response.raise_for_status()
    except httpx.HTTPStatusError:
        status = response.status_code

        if status == 401 or status == 403:
            raise ProviderAuthenticationError(provider_name)

        if status == 429:
            retry_after = response.headers.get("Retry-After")
            retry_seconds = None

            if retry_after:
                try:
                    retry_seconds = max(0.0, float(retry_after))
                except ValueError:
                    retry_seconds = None

            raise ProviderRateLimitError(
                provider_name=provider_name,
                retry_after_seconds=retry_seconds,
            )

        if status >= 500:
            raise ProviderServiceUnavailableError(
                provider_name,
                f"Provider returned HTTP {status}.",
            )

        if status == 404:
            raise MarketDataProviderError(
                provider_name=provider_name,
                message="Requested market resource was not found.",
                code=ProviderErrorCode.SYMBOL_NOT_FOUND,
                retryable=False,
            )

        raise MarketDataProviderError(
            provider_name=provider_name,
            message=f"Provider returned HTTP {status}.",
            code=ProviderErrorCode.REQUEST_ERROR,
            retryable=False,
          )
                  
