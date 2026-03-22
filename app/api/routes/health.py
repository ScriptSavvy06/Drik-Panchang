from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "database": "configured" if settings.database_url else "none",
        "redis": "configured" if settings.use_redis else "disabled"
    }

@router.get("/version")
def get_version():
    return {
        "version": settings.app_version
    }
