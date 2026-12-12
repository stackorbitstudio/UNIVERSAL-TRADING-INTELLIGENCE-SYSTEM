"""Shared asynchronous HTTP client factory."""

import httpx


def create_http_client(
    timeout: float = 20.0,
    user_agent: str = "UTIS-MarketData/1.0",
) -> httpx.AsyncClient:
    """Create a configured asynchronous HTTP client."""

    if timeout <= 0:
        raise ValueError("HTTP timeout must be positive.")

    if not user_agent.strip():
        raise ValueError("User-Agent cannot be empty.")

    limits = httpx.Limits(
        max_connections=100,
        max_keepalive_connections=20,
        keepalive_expiry=30.0,
    )

    return httpx.AsyncClient(
        timeout=httpx.Timeout(timeout),
        limits=limits,
        follow_redirects=True,
        headers={
            "Accept": "application/json",
            "User-Agent": user_agent,
        },
    )
