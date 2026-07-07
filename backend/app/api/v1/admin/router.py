from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin, get_db
from app.core.response import success_response, APIResponse
from app.schemas.admin import AdminActionRequest
from app.schemas.report import ReportReviewRequest
from app.services.admin_service import AdminService
from app.models.user import User

router = APIRouter()


@router.get("/dashboard", response_model=APIResponse)
async def get_dashboard(current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    stats = await service.get_dashboard_stats()
    return success_response(data=stats.model_dump())


@router.get("/users", response_model=APIResponse)
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: bool = Query(None),
    role: str = Query(None),
    search: str = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    filters = {}
    if is_active is not None:
        filters["is_active"] = is_active
    if role:
        filters["role"] = role
    if search:
        filters["search"] = search
    result = await service.get_users(page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/users/{user_id}", response_model=APIResponse)
async def get_user_details(user_id: UUID, current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    user = await service.get_user_details(user_id)
    return success_response(data=user.model_dump())


@router.post("/users/{user_id}/suspend", response_model=APIResponse)
async def suspend_user(user_id: UUID, reason: str = Body(..., embed=True), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    await service.suspend_user(user_id, current_admin.id, reason)
    return success_response(message="User suspended")


@router.post("/users/{user_id}/activate", response_model=APIResponse)
async def activate_user(user_id: UUID, current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    await service.activate_user(user_id, current_admin.id)
    return success_response(message="User activated")


@router.put("/users/{user_id}/role", response_model=APIResponse)
async def change_user_role(user_id: UUID, role: str = Body(..., embed=True), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    await service.manage_role(user_id, role, current_admin.id)
    return success_response(message="User role updated")


@router.delete("/users/{user_id}", response_model=APIResponse)
async def delete_user(user_id: UUID, current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    await service.delete_user(user_id, current_admin.id)
    return success_response(message="User deleted")


@router.get("/reports", response_model=APIResponse)
async def list_reports(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str = Query(None), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    result = await service.get_reports(page, page_size, status)
    return success_response(data=result.model_dump())


@router.put("/reports/{report_id}", response_model=APIResponse)
async def review_report(report_id: UUID, data: ReportReviewRequest, current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    from app.models.report import Report
    from datetime import datetime, timezone
    report = await db.get(Report, report_id)
    if not report:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Report not found")
    report.status = data.status
    report.reviewed_by_id = current_admin.id
    report.action_taken = data.action_taken
    report.moderation_note = data.moderation_note
    report.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    return success_response(message="Report reviewed")


@router.get("/audit-logs", response_model=APIResponse)
async def get_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    action: str = Query(None),
    entity_type: str = Query(None),
    user_id: UUID = Query(None),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    service = AdminService(db)
    filters = {}
    if action:
        filters["action"] = action
    if entity_type:
        filters["entity_type"] = entity_type
    if user_id:
        filters["user_id"] = str(user_id)
    result = await service.get_audit_logs(page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/analytics", response_model=APIResponse)
async def get_platform_analytics(period: str = Query("30d"), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    analytics = await service.get_platform_analytics(period)
    return success_response(data=analytics.model_dump())


@router.get("/moderation-queue", response_model=APIResponse)
async def get_moderation_queue(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    queue = await service.get_moderation_queue(page, page_size)
    return success_response(data=queue)


@router.post("/settings", response_model=APIResponse)
async def update_platform_settings(settings: dict = Body(...), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    from app.core.config import settings as app_settings
    return success_response(data=settings, message="Platform settings updated")


@router.get("/logs", response_model=APIResponse)
async def get_system_logs(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), severity: str = Query(None), current_admin: User = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    service = AdminService(db)
    result = await service.get_system_logs(page, page_size, severity)
    return success_response(data=result.model_dump())
