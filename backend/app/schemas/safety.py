from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic
from app.schemas.neighborhood import NeighborhoodResponse


class SafetyAlertType(str, Enum):
    CRIME = "crime"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    FIRE = "fire"
    NATURAL_DISASTER = "natural_disaster"
    TRAFFIC = "traffic"
    LOST_PET = "lost_pet"
    FOUND_PET = "found_pet"
    POWER_OUTAGE = "power_outage"
    MEDICAL_EMERGENCY = "medical_emergency"
    FLOODING = "flooding"
    ROAD_CLOSURE = "road_closure"
    OTHER = "other"


class SafetySeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SafetyAlertStatus(str, Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    UNVERIFIED = "unverified"
    DISMISSED = "dismissed"


class SafetyAlertCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    alert_type: SafetyAlertType
    severity: SafetySeverity = SafetySeverity.MEDIUM
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=255)
    neighborhood_id: Optional[UUID] = None
    is_anonymous: bool = False
    image_urls: Optional[List[str]] = None


class SafetyAlertUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    alert_type: Optional[SafetyAlertType] = None
    severity: Optional[SafetySeverity] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=255)
    neighborhood_id: Optional[UUID] = None
    is_anonymous: Optional[bool] = None
    image_urls: Optional[List[str]] = None
    status: Optional[SafetyAlertStatus] = None
    resolution_note: Optional[str] = Field(default=None, max_length=2000)


class SafetyAlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    alert_type: SafetyAlertType
    severity: SafetySeverity
    status: SafetyAlertStatus
    latitude: float
    longitude: float
    location_name: Optional[str] = None
    address: Optional[str] = None
    neighborhood_id: Optional[UUID] = None
    neighborhood: Optional[NeighborhoodResponse] = None
    reporter_id: Optional[UUID] = None
    reporter: Optional[UserPublic] = None
    is_anonymous: bool
    image_urls: Optional[List[str]] = None
    resolution_note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None


class SafetyAlertListResponse(BaseModel):
    items: List[SafetyAlertResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
