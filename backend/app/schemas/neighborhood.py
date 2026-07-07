from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NeighborhoodMemberRole(str, Enum):
    MEMBER = "member"
    MODERATOR = "moderator"
    ADMIN = "admin"
    OWNER = "owner"


class NeighborhoodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    is_private: bool = False


class NeighborhoodUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    city: Optional[str] = Field(default=None, min_length=1, max_length=100)
    state: Optional[str] = Field(default=None, min_length=1, max_length=100)
    country: Optional[str] = Field(default=None, min_length=1, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    is_private: Optional[bool] = None
    cover_image_url: Optional[str] = None
    rules: Optional[List["NeighborhoodRule"]] = None


class NeighborhoodRule(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=2000)


class NeighborhoodResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    latitude: float
    longitude: float
    city: str
    state: str
    country: str
    zip_code: Optional[str] = None
    cover_image_url: Optional[str] = None
    is_private: bool
    member_count: int = 0
    rules: Optional[List[NeighborhoodRule]] = None
    created_at: datetime
    updated_at: datetime


class NeighborhoodListResponse(BaseModel):
    items: List[NeighborhoodResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class JoinNeighborhoodRequest(BaseModel):
    pass


class NeighborhoodMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    username: str
    full_name: str
    profile_picture_url: Optional[str] = None
    role: NeighborhoodMemberRole
    joined_at: datetime


class NeighborhoodMemberListResponse(BaseModel):
    items: List[NeighborhoodMemberResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class NeighborhoodInviteRequest(BaseModel):
    invitee_email: str
    message: Optional[str] = Field(default=None, max_length=500)


class NeighborhoodStats(BaseModel):
    member_count: int
    post_count: int
    event_count: int
    active_members_7d: int
    active_members_30d: int
