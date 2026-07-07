from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserPublic


class EventType(str, Enum):
    IN_PERSON = "in_person"
    ONLINE = "online"
    HYBRID = "hybrid"


class EventCategory(str, Enum):
    SOCIAL = "social"
    COMMUNITY = "community"
    SPORTS = "sports"
    EDUCATION = "education"
    BUSINESS = "business"
    ARTS = "arts"
    MUSIC = "music"
    FOOD = "food"
    CHARITY = "charity"
    OTHER = "other"


class RSVPStatus(str, Enum):
    GOING = "going"
    INTERESTED = "interested"
    NOT_GOING = "not_going"
    MAYBE = "maybe"


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    neighborhood_id: UUID
    category: EventCategory = EventCategory.COMMUNITY
    event_type: EventType = EventType.IN_PERSON
    location_name: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=255)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    start_date: datetime
    end_date: datetime
    cover_image_url: Optional[str] = None
    max_attendees: Optional[int] = Field(default=None, gt=0)
    is_recurring: bool = False
    recurring_pattern: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, v: datetime, info: Any) -> datetime:
        start = info.data.get("start_date")
        if start and v <= start:
            raise ValueError("end_date must be after start_date")
        return v


class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    category: Optional[EventCategory] = None
    event_type: Optional[EventType] = None
    location_name: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=255)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    cover_image_url: Optional[str] = None
    max_attendees: Optional[int] = Field(default=None, gt=0)
    is_recurring: Optional[bool] = None
    recurring_pattern: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    status: Optional[str] = None


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    neighborhood_id: UUID
    category: EventCategory
    event_type: EventType
    location_name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    start_date: datetime
    end_date: datetime
    cover_image_url: Optional[str] = None
    max_attendees: Optional[int] = None
    is_recurring: bool = False
    recurring_pattern: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    status: str
    organizer_id: UUID
    organizer: Optional[UserPublic] = None
    rsvp_count: int = 0
    going_count: int = 0
    interested_count: int = 0
    user_rsvp_status: Optional[RSVPStatus] = None
    created_at: datetime
    updated_at: datetime


class EventListResponse(BaseModel):
    items: List[EventResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class EventAttendeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    username: str
    full_name: str
    profile_picture_url: Optional[str] = None
    status: RSVPStatus
    created_at: datetime


class RSVPRequest(BaseModel):
    status: RSVPStatus
