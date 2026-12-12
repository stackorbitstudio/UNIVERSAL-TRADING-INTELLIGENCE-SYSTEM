
import httpx

from app.market_data.providers.errors import (
    ProviderConnectionError,
    ProviderInvalidResponseError,
)
from app.market_data.providers.http_errors import (
    raise_for_provider_response,
)


async def get_json(
    client: httpx.AsyncClient,
    url: str,
    provider_name: str,
    params: dict | None = None,
) -> dict | list:
    """Send a GET request and safely return JSON data."""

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
    
