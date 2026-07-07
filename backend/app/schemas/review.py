from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserPublic


class ReviewEntityType(str, Enum):
    BUSINESS = "business"
    PRODUCT = "product"
    EVENT = "event"
    USER = "user"


class ReviewCreate(BaseModel):
    entity_type: ReviewEntityType
    entity_id: UUID
    rating: float = Field(ge=0.5, le=5.0)
    content: str = Field(min_length=1, max_length=2000)
    is_anonymous: bool = False


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    entity_type: ReviewEntityType
    entity_id: UUID
    rating: float
    content: str
    is_anonymous: bool
    reviewer_id: UUID
    reviewer: Optional[UserPublic] = None
    created_at: datetime
    updated_at: datetime


class ReviewListResponse(BaseModel):
    items: List[ReviewResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ReviewStatsResponse(BaseModel):
    average_rating: float
    total_reviews: int
    rating_distribution: Dict[int, int]
