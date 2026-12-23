import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.health import router as health_router
from app.api.v1.endpoints.signals import router as signals_router
from app.core.config import settings
from app.core.database import engine
from app.core.redis import close_redis_connection, redis_client
from app.market_data.providers.manager import MarketDataProviderManager


logger = logging.getLogger("utis.application")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the lifecycle of UTIS infrastructure services.

    Startup is fail-fast: the API does not report itself as ready when
    PostgreSQL or Redis is unavailable. Cleanup still runs if any startup
    step fails after the lifespan has begun.
    """
    provider_manager = MarketDataProviderManager()
    provider_start_attempted = False

    app.state.market_data_provider_manager = None

    try:
        # Verify PostgreSQL connectivity before accepting requests.
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        # Redis is a required infrastructure dependency for this build.
        await redis_client.ping()

        # Mark the attempt before calling start so partially registered
        # providers are also closed if registration raises an exception.
        provider_start_attempted = True
        provider_manager.start()
        app.state.market_data_provider_manager = provider_manager

        logger.info(
            "UTIS startup complete: PostgreSQL, Redis and "
            "market-data provider manager are ready."
        )

        yield

    finally:
        # Always attempt every cleanup operation. A failure while closing
        # one service must not prevent the remaining services from closing.
        app.state.market_data_provider_manager = None

        if provider_start_attempted:
            try:
                await provider_manager.close()
            except Exception:
                logger.exception(
                    "An error occurred while closing market-data providers."
                )

        try:
            await close_redis_connection()
        except Exception:
            logger.exception("An error occurred while closing Redis.")

        try:
            engine.dispose()
        except Exception:
            logger.exception("An error occurred while disposing the database engine.")

        logger.info("UTIS application shutdown cleanup finished.")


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
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)


app.include_router(
    health_router,
    prefix=settings.api_prefix,
)

app.include_router(
    signals_router,
    prefix=settings.api_prefix,
)


@app.get("/", tags=["System"])
async def root():
    """Return basic application identity without exposing infrastructure data."""
    return {
        "status": "online",
        "service": settings.app_name,
        "version": app.version,
    }
