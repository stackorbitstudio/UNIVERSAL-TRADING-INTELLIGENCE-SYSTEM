
"""Shared HTTP request helpers for market-data providers."""

import httpx

from app.market_data.providers.errors import (
    ProviderConnectionError,
    ProviderInvalidResponseError,
)
from app.market_data.providers.http_errors import (
    raise_for_provider_response,
)
from app.market_data.providers.retry import retry_provider_request


async def _get_json_once(
    client: httpx.AsyncClient,
    url: str,
    provider_name: str,
    params: dict | None = None,
) -> dict | list:
    """Perform one GET request and validate its JSON response."""

    try:
        response = await client.get(url, params=params)

    except httpx.TimeoutException as error:
        raise ProviderConnectionError(
            provider_name,
            "Provider request timed out.",
        ) from error

    except httpx.RequestError as error:
        raise ProviderConnectionError(
            provider_name,
            "Unable to connect to market-data provider.",
        ) from error

    raise_for_provider_response(response, provider_name)

    try:
        data = response.json()
    except ValueError as error:
        raise ProviderInvalidResponseError(
            provider_name,
            "Provider returned invalid JSON.",
        ) from error

    if not isinstance(data, (dict, list)):
        raise ProviderInvalidResponseError(
            provider_name,
            "Provider JSON response must be an object or array.",
        )

    return data


async def get_json(
    client: httpx.AsyncClient,
    url: str,
    provider_name: str,
    params: dict | None = None,
) -> dict | list:
    """Send a GET request with controlled retries."""

    return await retry_provider_request(
        lambda: _get_json_once(
            client=client,
            url=url,
            provider_name=provider_name,
            params=params,
        ),
        max_attempts=3,
        base_delay_seconds=1.0,
        max_delay_seconds=10.0,
    )
    
