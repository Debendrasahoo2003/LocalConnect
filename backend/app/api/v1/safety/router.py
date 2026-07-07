from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_moderator, get_db
from app.core.response import success_response, APIResponse
from app.schemas.safety import (
    SafetyAlertCreate,
    SafetyAlertUpdate,
    SafetyAlertStatus,
    SafetySeverity,
)
from app.services.safety_service import SafetyService
from app.models.user import User

router = APIRouter()


@router.post("/alerts", response_model=APIResponse, status_code=201)
async def create_safety_alert(data: SafetyAlertCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    alert = await service.create_alert(data, current_user.id)
    return success_response(data=alert.model_dump(), message="Safety alert created")


@router.get("/alerts", response_model=APIResponse)
async def browse_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    alert_type: str = Query(None),
    severity: str = Query(None),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    if alert_type:
        service = SafetyService(db)
        result = await service.get_alerts_by_type(alert_type, page, page_size)
    else:
        from app.models.safety_alert import SafetyAlert
        from app.schemas.safety import SafetyAlertResponse, SafetyAlertListResponse
        from sqlalchemy import select, func, desc, and_
        from sqlalchemy.orm import joinedload

        conditions = []
        if severity:
            conditions.append(SafetyAlert.severity == severity.upper())
        if status:
            conditions.append(SafetyAlert.status == status.upper())

        stmt = select(SafetyAlert).where(and_(*conditions) if conditions else True).options(joinedload(SafetyAlert.reporter), joinedload(SafetyAlert.neighborhood)).offset((page - 1) * page_size).limit(page_size).order_by(desc(SafetyAlert.created_at))
        items = (await db.execute(stmt)).unique().scalars().all()
        count_stmt = select(func.count(SafetyAlert.id)).where(and_(*conditions) if conditions else True)
        total = (await db.execute(count_stmt)).scalar() or 0
        result = SafetyAlertListResponse(items=[SafetyAlertResponse.model_validate(a) for a in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump() if hasattr(result, 'model_dump') else result)


@router.get("/alerts/active", response_model=APIResponse)
async def get_active_alerts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    result = await service.get_active_alerts(page, page_size)
    return success_response(data=result.model_dump())


@router.get("/alerts/nearby", response_model=APIResponse)
async def get_nearby_alerts(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), alert_type: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    result = await service.get_nearby_alerts(lat, lng, radius, page, page_size, alert_type)
    return success_response(data=result.model_dump())


@router.get("/alerts/{alert_id}", response_model=APIResponse)
async def get_safety_alert(alert_id: UUID, db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    alert = await service.get_alert(alert_id)
    return success_response(data=alert.model_dump())


@router.put("/alerts/{alert_id}", response_model=APIResponse)
async def update_safety_alert(alert_id: UUID, data: SafetyAlertUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    alert = await service.update_alert(alert_id, data, current_user.id)
    return success_response(data=alert.model_dump(), message="Alert updated")


@router.post("/alerts/{alert_id}/resolve", response_model=APIResponse)
async def resolve_alert(alert_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    await service.resolve_alert(alert_id, current_user.id)
    return success_response(message="Alert resolved")


@router.post("/alerts/{alert_id}/verify", response_model=APIResponse)
async def verify_alert(alert_id: UUID, current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = SafetyService(db)
    await service.verify_alert(alert_id, current_moderator.id)
    return success_response(message="Alert verified")
