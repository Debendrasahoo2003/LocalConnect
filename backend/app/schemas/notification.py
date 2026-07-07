from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NotificationType(str, Enum):
    POST_LIKE = "post_like"
    POST_COMMENT = "post_comment"
    COMMENT_REPLY = "comment_reply"
    POST_SHARE = "post_share"
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPT = "friend_accept"
    NEIGHBORHOOD_INVITE = "neighborhood_invite"
    NEIGHBORHOOD_JOIN = "neighborhood_join"
    MESSAGE_RECEIVED = "message_received"
    MARKETPLACE_OFFER = "marketplace_offer"
    MARKETPLACE_ACCEPTED = "marketplace_accepted"
    BUSINESS_FOLLOW = "business_follow"
    EVENT_REMINDER = "event_reminder"
    EVENT_INVITE = "event_invite"
    SAFETY_ALERT = "safety_alert"
    MENTION = "mention"
    SYSTEM_ANNOUNCEMENT = "system_announcement"
    REVIEW_RECEIVED = "review_received"


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    type: NotificationType
    title: str
    body: str
    data: Optional[Dict[str, Any]] = None
    image_url: Optional[str] = None
    is_read: bool = False
    read_at: Optional[datetime] = None
    created_at: datetime


class NotificationListResponse(BaseModel):
    items: List[NotificationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    unread_count: int = 0


class NotificationPreferencesUpdate(BaseModel):
    push_enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    sms_enabled: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None


class MarkNotificationReadRequest(BaseModel):
    notification_ids: Optional[List[UUID]] = None
    all: bool = False


class UnreadCountResponse(BaseModel):
    count: int
