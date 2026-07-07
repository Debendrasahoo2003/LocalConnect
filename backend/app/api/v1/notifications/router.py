from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.notification import (
    MarkNotificationReadRequest,
    NotificationPreferencesUpdate,
)
from app.services.notification_service import NotificationService
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=APIResponse)
async def list_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = NotificationService(db)
    result = await service.get_user_notifications(current_user.id, page, page_size, unread_only)
    return success_response(data=result.model_dump())


@router.get("/unread-count", response_model=APIResponse)
async def get_unread_count(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    count = await service.get_unread_count(current_user.id)
    return success_response(data={"count": count})


@router.put("/read", response_model=APIResponse)
async def mark_notifications_read(data: MarkNotificationReadRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    if data.all:
        await service.mark_all_read(current_user.id)
    elif data.notification_ids:
        await service.mark_read(current_user.id, data.notification_ids)
    return success_response(message="Notifications marked as read")


@router.put("/read-all", response_model=APIResponse)
async def mark_all_notifications_read(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    await service.mark_all_read(current_user.id)
    return success_response(message="All notifications marked as read")


@router.get("/preferences", response_model=APIResponse)
async def get_notification_preferences(current_user: User = Depends(get_current_user)):
    return success_response(data={
        "push_enabled": True,
        "email_enabled": True,
        "sms_enabled": False,
        "preferences": getattr(current_user, "notification_preferences", {}),
    })


@router.put("/preferences", response_model=APIResponse)
async def update_notification_preferences(data: NotificationPreferencesUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    await service.update_preferences(current_user.id, data.model_dump(exclude_unset=True))
    return success_response(message="Notification preferences updated")
