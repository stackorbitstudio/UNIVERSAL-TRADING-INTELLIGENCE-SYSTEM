
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description=(
        "Crypto and Forex Trading Intelligence API"
    ),
    version="0.1.0",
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


@app.get("/", tags=["System"])
async def root():
    return {
        "name": settings.app_name,
        "status": "online",
        "version": "0.1.0"
    }
  
