from fastapi import APIRouter, status
from app.core.config import settings
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/health", tags=["health"])
logger = get_logger(__name__)


@router.get("", status_code=status.HTTP_200_OK)
async def health_check() -> dict:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> dict:
    """Readiness check - verifies dependencies"""
    from app.db.base import SessionLocal
    
    try:
        # Try to connect to database
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        
        return {
            "ready": True,
            "database": "connected",
            "app_name": settings.APP_NAME,
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return {
            "ready": False,
            "database": "disconnected",
            "error": str(e),
        }
