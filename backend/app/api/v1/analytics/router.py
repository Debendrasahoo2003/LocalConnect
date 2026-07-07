from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin, get_db
from app.core.response import success_response, APIResponse
from app.services.analytics_service import AnalyticsService
from app.models.user import User

router = APIRouter()


@router.get("/overview", response_model=APIResponse)
async def get_overview_metrics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    dau = await service.get_dau(period)
    mau = await service.get_mau("6m")
    engagement = await service.get_engagement_metrics(period)
    return success_response(data={
        "dau": dau,
        "mau": mau,
        "engagement": engagement,
        "period": period,
    })


@router.get("/users", response_model=APIResponse)
async def get_user_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    growth = await service.get_growth_metrics(period)
    dau = await service.get_dau(period)
    mau = await service.get_mau("6m")
    return success_response(data={
        "growth": growth,
        "dau": dau,
        "mau": mau,
    })


@router.get("/engagement", response_model=APIResponse)
async def get_engagement_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    metrics = await service.get_engagement_metrics(period)
    return success_response(data=metrics)


@router.get("/marketplace", response_model=APIResponse)
async def get_marketplace_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    analytics = await service.get_marketplace_analytics(period)
    return success_response(data=analytics)


@router.get("/businesses", response_model=APIResponse)
async def get_business_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    analytics = await service.get_business_analytics(period)
    return success_response(data=analytics)


@router.get("/neighborhoods", response_model=APIResponse)
async def get_neighborhood_analytics(current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    neighborhoods = await service.get_popular_neighborhoods(10)
    return success_response(data={
        "popular_neighborhoods": [n.model_dump() for n in neighborhoods],
    })


@router.get("/growth", response_model=APIResponse)
async def get_growth_metrics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    metrics = await service.get_growth_metrics(period)
    return success_response(data=metrics)


@router.get("/revenue", response_model=APIResponse)
async def get_revenue_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AnalyticsService(db)
    analytics = await service.get_revenue_analytics(period)
    return success_response(data=analytics)
