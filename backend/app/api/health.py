from datetime import datetime, timezone
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.core.database import engine
from app.core.redis import redis_client
from app.core.config import settings

router = APIRouter()

@router.get("/health")
async def health_check():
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

    overall_status = "healthy" if database_status == "healthy" and redis_status == "healthy" else "degraded"

    response = {
        "status": overall_status,
        "service": "UTIS API",
        "version": "0.1.0",
        "environment": settings.environment,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "components": {
            "database": database_status,
            "redis": redis_status,
        },
    }
    status_code = 200 if overall_status == "healthy" else 503
    return JSONResponse(content=response, status_code=status_code)
