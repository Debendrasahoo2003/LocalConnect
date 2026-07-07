from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from app.core.database import get_db
from app.core.cache import get_redis
from app.core.response import success_response, APIResponse

router = APIRouter()


@router.get("/health", response_model=APIResponse)
async def health_check():
    return success_response(
        data={
            "status": "healthy",
            "service": "LocalConnect API",
        },
        message="Service is running",
    )


@router.get("/health/db", response_model=APIResponse)
async def db_health(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        return success_response(
            data={"status": "healthy", "database": "postgresql"},
            message="Database is connected",
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}",
        )


@router.get("/health/redis", response_model=APIResponse)
async def redis_health(redis: Redis = Depends(get_redis)):
    try:
        await redis.ping()
        return success_response(
            data={"status": "healthy", "cache": "redis"},
            message="Redis is connected",
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Redis connection failed: {str(e)}",
        )


@router.get("/health/full", response_model=APIResponse)
async def full_health(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    health_status = {
        "service": "healthy",
        "database": "unknown",
        "redis": "unknown",
        "version": "1.0.0",
        "uptime": None,
    }

    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        health_status["database"] = "healthy"
    except Exception:
        health_status["database"] = "unhealthy"
        health_status["service"] = "degraded"

    try:
        await redis.ping()
        health_status["redis"] = "healthy"
    except Exception:
        health_status["redis"] = "unhealthy"
        health_status["service"] = "degraded"

    return success_response(data=health_status)
