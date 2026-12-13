from fastapi import APIRouter
from datetime import datetime
from app.schemas import HealthCheck

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthCheck)
def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        timestamp=datetime.utcnow()
    )