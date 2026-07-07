from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.category import CategoryResponse
from app.schemas.user import UserPublic


class BusinessCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    category_id: UUID
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    business_hours: Optional[Dict[str, Any]] = None
    social_links: Optional[Dict[str, str]] = None
    special_offers: Optional[List[str]] = None


class BusinessUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    category_id: Optional[UUID] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = Field(default=None, min_length=1, max_length=255)
    city: Optional[str] = Field(default=None, min_length=1, max_length=100)
    state: Optional[str] = Field(default=None, min_length=1, max_length=100)
    country: Optional[str] = Field(default=None, min_length=1, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    business_hours: Optional[Dict[str, Any]] = None
    social_links: Optional[Dict[str, str]] = None
    special_offers: Optional[List[str]] = None
    cover_image_url: Optional[str] = None
    logo_url: Optional[str] = None
    is_verified: Optional[bool] = None


class BusinessResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    category_id: UUID
    category: Optional[CategoryResponse] = None
    owner_id: UUID
    owner: Optional[UserPublic] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: str
    city: str
    state: str
    country: str
    zip_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    cover_image_url: Optional[str] = None
    logo_url: Optional[str] = None
    business_hours: Optional[Dict[str, Any]] = None
    social_links: Optional[Dict[str, str]] = None
    special_offers: Optional[List[str]] = None
    is_verified: bool = False
    is_active: bool = True
    review_count: int = 0
    average_rating: float = 0.0
    is_followed: bool = False
    created_at: datetime
    updated_at: datetime


class BusinessListResponse(BaseModel):
    items: List[BusinessResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PromotionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=2000)
    discount_percentage: Optional[float] = Field(default=None, ge=0, le=100)
    coupon: Optional[str] = None
    start_date: datetime
    end_date: datetime
    image_url: Optional[str] = None
    terms_conditions: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, v: datetime, info: Any) -> datetime:
        start = info.data.get("start_date")
        if start and v <= start:
            raise ValueError("end_date must be after start_date")
        return v


class PromotionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    business_id: UUID
    title: str
    description: str
    discount_percentage: Optional[float] = None
    coupon: Optional[str] = None
    start_date: datetime
    end_date: datetime
    image_url: Optional[str] = None
    terms_conditions: Optional[str] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
