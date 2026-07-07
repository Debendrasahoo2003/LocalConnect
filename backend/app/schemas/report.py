from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic


class ReportEntityType(str, Enum):
    POST = "post"
    COMMENT = "comment"
    USER = "user"
    BUSINESS = "business"
    MARKETPLACE_LISTING = "marketplace_listing"
    EVENT = "event"
    MESSAGE = "message"
    SAFETY_ALERT = "safety_alert"


class ReportStatus(str, Enum):
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class ReportCreate(BaseModel):
    entity_type: ReportEntityType
    entity_id: UUID
    reason: str = Field(min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=2000)
    is_anonymous: bool = False


class ReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    entity_type: ReportEntityType
    entity_id: UUID
    reason: str
    description: Optional[str] = None
    status: ReportStatus
    is_anonymous: bool
    reporter_id: UUID
    reporter: Optional[UserPublic] = None
    reviewer_id: Optional[UUID] = None
    reviewer: Optional[UserPublic] = None
    action_taken: Optional[str] = None
    moderation_note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None


class ReportListResponse(BaseModel):
    items: List[ReportResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ReportReviewRequest(BaseModel):
    status: ReportStatus
    action_taken: Optional[str] = Field(default=None, max_length=500)
    moderation_note: Optional[str] = Field(default=None, max_length=2000)
