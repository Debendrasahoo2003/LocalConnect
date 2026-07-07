from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Success"
    data: Optional[T] = None
    meta: Optional[dict[str, Any]] = None


class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Success"
    data: list[T]
    meta: Optional[dict[str, Any]] = None
    pagination: "PaginationMeta"


class PaginationMeta(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int
    has_next: bool
    has_prev: bool


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    data: None = None
    meta: Optional[dict[str, Any]] = None


def success_response(
    data: Any = None,
    message: str = "Success",
    meta: Optional[dict[str, Any]] = None,
) -> APIResponse:
    return APIResponse(success=True, message=message, data=data, meta=meta)


def error_response(
    message: str = "Error",
    meta: Optional[dict[str, Any]] = None,
) -> APIResponse:
    return APIResponse(success=False, message=message, data=None, meta=meta)


def paginated_response(
    data: list[Any],
    total: int,
    page: int,
    per_page: int,
    message: str = "Success",
    meta: Optional[dict[str, Any]] = None,
) -> PaginatedResponse:
    total_pages = max(1, (total + per_page - 1) // per_page)
    pagination = PaginationMeta(
        page=page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )
    return PaginatedResponse(
        success=True,
        message=message,
        data=data,
        meta=meta,
        pagination=pagination,
    )
