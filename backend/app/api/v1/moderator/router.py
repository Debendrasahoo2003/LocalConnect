from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_moderator, get_db
from app.core.response import success_response, APIResponse
from app.schemas.report import ReportReviewRequest
from app.services.moderator_service import ModeratorService
from app.models.user import User

router = APIRouter()


@router.get("/posts/pending", response_model=APIResponse)
async def get_pending_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    result = await service.get_pending_posts(page, page_size)
    return success_response(data=result.model_dump())


@router.post("/posts/{post_id}/approve", response_model=APIResponse)
async def approve_post(post_id: UUID, current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.approve_post(post_id, current_moderator.id)
    return success_response(message="Post approved")


@router.post("/posts/{post_id}/reject", response_model=APIResponse)
async def reject_post(post_id: UUID, reason: str = Body(..., embed=True), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.reject_post(post_id, current_moderator.id, reason)
    return success_response(message="Post rejected")


@router.get("/reports/pending", response_model=APIResponse)
async def get_pending_reports(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    result = await service.get_pending_reports(page, page_size)
    return success_response(data=result.model_dump())


@router.put("/reports/{report_id}", response_model=APIResponse)
async def review_report(report_id: UUID, data: ReportReviewRequest, current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.review_report(report_id, current_moderator.id, data.status.value, data.action_taken)
    return success_response(message="Report reviewed")


@router.get("/businesses/pending", response_model=APIResponse)
async def get_pending_businesses(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    result = await service.get_pending_businesses(page, page_size)
    return success_response(data=result.model_dump())


@router.post("/businesses/{business_id}/verify", response_model=APIResponse)
async def verify_business(business_id: UUID, current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.verify_business(business_id, current_moderator.id)
    return success_response(message="Business verified")


@router.get("/events/pending", response_model=APIResponse)
async def get_pending_events(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    result = await service.get_pending_events(page, page_size)
    return success_response(data=result.model_dump())


@router.post("/events/{event_id}/approve", response_model=APIResponse)
async def approve_event(event_id: UUID, current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.approve_event(event_id, current_moderator.id)
    return success_response(message="Event approved")


@router.post("/events/{event_id}/reject", response_model=APIResponse)
async def reject_event(event_id: UUID, reason: str = Body(None, embed=True), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    from app.models.event import Event
    from app.models.enums import ModerationStatus
    event = await db.get(Event, event_id)
    if not event:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Event not found")
    event.moderation_status = ModerationStatus.REJECTED
    event.moderation_note = reason
    await db.commit()
    return success_response(message="Event rejected")


@router.post("/users/{user_id}/suspend", response_model=APIResponse)
async def suspend_user(user_id: UUID, reason: str = Body(None, embed=True), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    service = ModeratorService(db)
    await service.suspend_user(user_id, current_moderator.id, reason or "Violated community guidelines")
    return success_response(message="User suspended")


@router.post("/users/{user_id}/warn", response_model=APIResponse)
async def warn_user(user_id: UUID, message: str = Body(..., embed=True), current_moderator: User = Depends(get_current_moderator), db: AsyncSession = Depends(get_db)):
    from app.models.user import User as UserModel
    from app.core.exceptions import NotFoundException
    user = await db.get(UserModel, user_id)
    if not user:
        raise NotFoundException("User not found")
    user.warning_count = getattr(user, "warning_count", 0) + 1
    await db.commit()
    return success_response(message="User warned")
