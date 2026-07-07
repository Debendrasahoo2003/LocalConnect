from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic


class AdminAction(str, Enum):
    BAN_USER = "ban_user"
    UNBAN_USER = "unban_user"
    DELETE_POST = "delete_post"
    LOCK_POST = "lock_post"
    DELETE_COMMENT = "delete_comment"
    VERIFY_USER = "verify_user"
    VERIFY_BUSINESS = "verify_business"
    REMOVE_BUSINESS = "remove_business"
    REMOVE_MARKETPLACE = "remove_marketplace"
    MODERATE_NEIGHBORHOOD = "moderate_neighborhood"
    RESOLVE_REPORT = "resolve_report"
    DISMISS_REPORT = "dismiss_report"
    SYSTEM_ANNOUNCEMENT = "system_announcement"
    CHANGE_ROLE = "change_role"


class DashboardStatsResponse(BaseModel):
    dau: int = 0
    mau: int = 0
    total_users: int = 0
    total_posts: int = 0
    total_comments: int = 0
    total_businesses: int = 0
    total_marketplace: int = 0
    total_events: int = 0
    total_reports: int = 0
    revenue: float = 0.0
    growth_percentages: Dict[str, float] = Field(default_factory=dict)


class SystemLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    level: str
    message: str
    module: Optional[str] = None
    user_id: Optional[UUID] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_id: UUID
    actor: Optional[UserPublic] = None
    action: str
    entity_type: str
    entity_id: UUID
    changes: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime


class AuditLogListResponse(BaseModel):
    items: List[AuditLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class AdminActionRequest(BaseModel):
    action: AdminAction
    entity_type: str
    entity_id: UUID
    reason: str = Field(min_length=1, max_length=1000)


class UserManagementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user: UserPublic
    email: str
    role: str
    is_active: bool
    is_verified: bool
    is_email_verified: bool
    is_banned: bool
    banned_at: Optional[datetime] = None
    ban_reason: Optional[str] = None
    post_count: int = 0
    report_count: int = 0
    report_received_count: int = 0
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class TimeSeriesDataPoint(BaseModel):
    date: str
    value: float


class PlatformAnalyticsResponse(BaseModel):
    total_users: int
    total_posts: int
    total_comments: int
    total_businesses: int
    total_marketplace_listings: int
    total_events: int
    dau: int
    mau: int
    new_users_today: int
    new_posts_today: int
    active_neighborhoods: int
    user_growth: List[TimeSeriesDataPoint]
    post_growth: List[TimeSeriesDataPoint]
    engagement_metrics: Dict[str, Any]
    retention_rate: float = 0.0
    average_session_duration: Optional[float] = None
    top_neighborhoods: List[Dict[str, Any]]
    top_categories: List[Dict[str, Any]]
