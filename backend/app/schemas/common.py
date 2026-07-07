from datetime import datetime, timezone
from typing import Any, Generic, List, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field
from typing_extensions import Literal

T = TypeVar("T")


class ApiMessage(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    detail: str
    code: str
    errors: Optional[List[dict]] = None


class IDResponse(BaseModel):
    id: UUID


class SuccessResponse(BaseModel):
    success: bool = True
    message: str


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class SortParams(BaseModel):
    sort_by: str = Field(default="created_at")
    sort_order: Literal["asc", "desc"] = Field(default="desc")


class FilterParams(BaseModel):
    search: Optional[str] = None
    is_active: Optional[bool] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    updated_after: Optional[datetime] = None
    updated_before: Optional[datetime] = None


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
