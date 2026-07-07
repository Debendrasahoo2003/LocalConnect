from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserPublic


class PostType(str, Enum):
    GENERAL = "general"
    QUESTION = "question"
    ALERT = "alert"
    EVENT = "event"
    MARKETPLACE = "marketplace"
    POLL = "poll"
    LOST_AND_FOUND = "lost_and_found"
    RECOMMENDATION = "recommendation"
    APPRECIATION = "appreciation"


class PostVisibility(str, Enum):
    PUBLIC = "public"
    NEIGHBORHOOD = "neighborhood"
    PRIVATE = "private"


class PostCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    type: PostType = PostType.GENERAL
    visibility: PostVisibility = PostVisibility.NEIGHBORHOOD
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    location_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    hashtags: Optional[List[str]] = None
    mentions: Optional[List[UUID]] = None
    tags: Optional[List[str]] = None
    scheduled_at: Optional[datetime] = None
    is_pinned: bool = False


class PostUpdate(BaseModel):
    content: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    type: Optional[PostType] = None
    visibility: Optional[PostVisibility] = None
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    location_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    hashtags: Optional[List[str]] = None
    mentions: Optional[List[UUID]] = None
    tags: Optional[List[str]] = None
    scheduled_at: Optional[datetime] = None
    is_pinned: Optional[bool] = None


class PostImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    image_url: str
    thumbnail_url: Optional[str] = None
    alt_text: Optional[str] = None
    sort_order: int = 0


class PostReactionResponse(BaseModel):
    reaction_type: str
    count: int
    user_has_reacted: bool


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    content: str
    type: PostType
    visibility: PostVisibility
    author_id: UUID
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    location_name: Optional[str] = None
    hashtags: Optional[List[str]] = None
    mentions: Optional[List[UUID]] = None
    tags: Optional[List[str]] = None
    is_pinned: bool
    is_locked: bool
    status: str
    author: Optional[UserPublic] = None
    images: Optional[List[PostImageResponse]] = None
    comment_count: int = 0
    like_count: int = 0
    share_count: int = 0
    view_count: int = 0
    is_bookmarked: bool = False
    user_reaction: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    scheduled_at: Optional[datetime] = None
    published_at: Optional[datetime] = None


class PostListResponse(BaseModel):
    items: List[PostResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    trending: Optional[List[PostResponse]] = None
    pinned: Optional[List[PostResponse]] = None
    recommended: Optional[List[PostResponse]] = None
