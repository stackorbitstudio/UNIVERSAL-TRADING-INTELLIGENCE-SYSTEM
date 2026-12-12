
import httpx


def create_http_client() -> httpx.AsyncClient:
    """
    Create a shared async HTTP client for market-data providers.
    """

    timeout = httpx.Timeout(
        connect=10.0,
        read=20.0,
        write=10.0,
        pool=10.0,
    )

    limits = httpx.Limits(
        max_connections=100,
        max_keepalive_connections=20,
        keepalive_expiry=30.0,
    )

    return httpx.AsyncClient(
        timeout=timeout,
        limits=limits,
        follow_redirects=True,
        headers={
            "Accept": "application/json",
            "User-Agent": "UTIS-MarketData/1.0",
        },
  )
  
