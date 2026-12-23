from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine
from app.core.redis import redis_client


router = APIRouter()


def build_health_response(
    status: str,
    database_status: str | None = None,
    redis_status: str | None = None,
) -> dict:
    """Build a consistent health response."""
    response = {
        "status": status,
        "service": "UTIS API",
        "version": "0.1.0",
        "environment": settings.environment,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    if database_status is not None and redis_status is not None:
        response["components"] = {
            "database": database_status,
            "redis": redis_status,
        }

    return response


@router.get("/live", tags=["Health"])
async def liveness_check():
    """
    Confirm that the API process is running.

    This endpoint intentionally does not check external services.
    """
    return build_health_response("alive")


async def check_dependencies():
    """Check PostgreSQL and Redis independently."""
    database_status = "healthy"
    redis_status = "healthy"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        database_status = "unavailable"

    try:
        await redis_client.ping()
    except Exception:
        redis_status = "unavailable"

    return database_status, redis_status


@router.get("/ready", tags=["Health"])
async def readiness_check():
    """
    Confirm that required infrastructure is available.
    """
    database_status, redis_status = await check_dependencies()

    is_ready = (
        database_status == "healthy"
        and redis_status == "healthy"
    )

    response = build_health_response(
        "healthy" if is_ready else "degraded",
        database_status,
        redis_status,
    )

    return JSONResponse(
        content=response,
        status_code=200 if is_ready else 503,
    )


@router.get("/health", tags=["Health"])
async def health_check():
    """
    Backward-compatible health endpoint.

    Existing monitoring and Docker health checks can continue
    using this endpoint.
    """
    return await readiness_check()
