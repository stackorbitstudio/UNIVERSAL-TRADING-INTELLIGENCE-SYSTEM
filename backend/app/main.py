from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.health import router as health_router
from app.api.v1.endpoints.signals import router as signals_router
from app.core.config import settings
from app.core.database import engine
from app.core.redis import redis_client, close_redis_connection
from app.market_data.providers.manager import MarketDataProviderManager


market_data_provider_manager = MarketDataProviderManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    await redis_client.ping()

    market_data_provider_manager.start()

    app.state.market_data_provider_manager = (
        market_data_provider_manager
    )

    print(
        "UTIS Startup OK - Database + Redis + "
        "Market Data Providers initialized"
    )

    try:
        yield
    finally:
        try:
            await market_data_provider_manager.close()
        finally:
            try:
                await close_redis_connection()
            finally:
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
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


app.include_router(
    health_router,
    prefix=settings.api_prefix,
)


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
