from typing import Any, Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: Optional[str] = None,
        extra: Optional[dict[str, Any]] = None,
    ):
        self.status_code = status_code
        self.detail = detail
        self.error_code = error_code
        self.extra = extra or {}

    def __str__(self) -> str:
        return self.detail


class NotFoundException(AppException):
    def __init__(
        self,
        detail: str = "Resource not found",
        error_code: Optional[str] = "NOT_FOUND",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=404, detail=detail, error_code=error_code, extra=extra)


class BadRequestException(AppException):
    def __init__(
        self,
        detail: str = "Bad request",
        error_code: Optional[str] = "BAD_REQUEST",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=400, detail=detail, error_code=error_code, extra=extra)


class UnauthorizedException(AppException):
    def __init__(
        self,
        detail: str = "Not authenticated",
        error_code: Optional[str] = "UNAUTHORIZED",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=401, detail=detail, error_code=error_code, extra=extra)


class ForbiddenException(AppException):
    def __init__(
        self,
        detail: str = "Forbidden",
        error_code: Optional[str] = "FORBIDDEN",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=403, detail=detail, error_code=error_code, extra=extra)


class ConflictException(AppException):
    def __init__(
        self,
        detail: str = "Resource conflict",
        error_code: Optional[str] = "CONFLICT",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=409, detail=detail, error_code=error_code, extra=extra)


class RateLimitExceeded(AppException):
    def __init__(
        self,
        detail: str = "Rate limit exceeded. Try again later.",
        error_code: Optional[str] = "RATE_LIMIT_EXCEEDED",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=429, detail=detail, error_code=error_code, extra=extra)


class ValidationException(AppException):
    def __init__(
        self,
        detail: str = "Validation error",
        error_code: Optional[str] = "VALIDATION_ERROR",
        extra: Optional[dict[str, Any]] = None,
    ):
        super().__init__(status_code=422, detail=detail, error_code=error_code, extra=extra)


def error_handler(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.detail,
                "data": None,
                "meta": {
                    "error_code": exc.error_code,
                    **exc.extra,
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "An unexpected error occurred",
                "data": None,
                "meta": {
                    "error_code": "INTERNAL_SERVER_ERROR",
                },
            },
        )
