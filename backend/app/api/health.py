
from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": "UTIS API",
        "message": "Backend is running successfully.",
        "phase": 1
    }
  
