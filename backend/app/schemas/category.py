from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CategoryType(str, Enum):
    BUSINESS = "business"
    MARKETPLACE = "marketplace"
    EVENT = "event"
    POST = "post"


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    icon: Optional[str] = None
    parent_id: Optional[UUID] = None
    sort_order: int = 0
    type: CategoryType


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    parent_id: Optional[UUID] = None
    children: Optional[List[CategoryResponse]] = None
    sort_order: int = 0
    type: CategoryType
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class CategoryListResponse(BaseModel):
    items: List[CategoryResponse]
    total: int


CategoryResponse.model_rebuild()
