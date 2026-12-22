
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.health import router as health_router
from app.api.v1.endpoints.signals import router as signals_router
from app.core.config import settings
from app.core.database import engine
from app.core.redis import redis_client, close_redis_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    await redis_client.ping()

    print("UTIS Startup OK - Database + Redis connected")

    yield

    await close_redis_connection()
    engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=(
        "Universal Trading Intelligence System for "
        "cryptocurrency and forex market research."
    ),
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# Existing health endpoint.
app.include_router(
    health_router,
    prefix=settings.api_prefix,
)


# UTIS-owned strategy signal generation endpoint.
app.include_router(
    signals_router,
    prefix=settings.api_prefix,
)


@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "Universal Trading Intelligence System",
        "version": "0.1.0",
    }
    
