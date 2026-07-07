from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.category import CategoryResponse
from app.schemas.user import UserPublic


class MarketplaceCondition(str, Enum):
    NEW = "new"
    LIKE_NEW = "like_new"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class MarketplaceListingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    price: float = Field(gt=0)
    original_price: Optional[float] = Field(default=None, gt=0)
    is_negotiable: bool = False
    condition: MarketplaceCondition = MarketplaceCondition.GOOD
    category_id: UUID
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    location_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    images: Optional[List[str]] = None


class MarketplaceListingUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    price: Optional[float] = Field(default=None, gt=0)
    original_price: Optional[float] = Field(default=None, gt=0)
    is_negotiable: Optional[bool] = None
    condition: Optional[MarketplaceCondition] = None
    category_id: Optional[UUID] = None
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    location_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    location_name: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    zip_code: Optional[str] = Field(default=None, max_length=20)
    images: Optional[List[str]] = None
    status: Optional[str] = None


class MarketplaceImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    image_url: str
    thumbnail_url: Optional[str] = None
    alt_text: Optional[str] = None
    sort_order: int = 0


class MarketplaceListingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    price: float
    original_price: Optional[float] = None
    is_negotiable: bool = False
    condition: MarketplaceCondition
    status: str
    category_id: UUID
    category: Optional[CategoryResponse] = None
    seller_id: UUID
    seller: Optional[UserPublic] = None
    neighborhood_id: Optional[UUID] = None
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    location_name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    images: Optional[List[MarketplaceImageResponse]] = None
    is_in_wishlist: bool = False
    created_at: datetime
    updated_at: datetime


class MarketplaceListingListResponse(BaseModel):
    items: List[MarketplaceListingResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class OfferCreate(BaseModel):
    listing_id: UUID
    amount: float = Field(gt=0)
    message: Optional[str] = Field(default=None, max_length=1000)


class OfferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    listing_id: UUID
    amount: float
    message: Optional[str] = None
    status: str
    buyer_id: UUID
    buyer: Optional[UserPublic] = None
    counter_amount: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class OfferUpdate(BaseModel):
    counter_amount: Optional[float] = Field(default=None, gt=0)
    status: Optional[str] = None


class WishlistResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    price: float
    condition: MarketplaceCondition
    images: Optional[List[MarketplaceImageResponse]] = None
    seller_id: UUID
    created_at: datetime
