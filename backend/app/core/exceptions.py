"""Custom domain exceptions and centralized FastAPI exception handlers."""

import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger("dz_stagetrack")


class AppException(Exception):
    """Base application exception mapped to a consistent HTTP error payload."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        code: str = "BAD_REQUEST",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.extra = extra or {}


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found.", code: str = "NOT_FOUND") -> None:
        super().__init__(message=message, status_code=status.HTTP_404_NOT_FOUND, code=code)


class UnauthorizedException(AppException):
    def __init__(
        self, message: str = "Authentication required.", code: str = "UNAUTHORIZED"
    ) -> None:
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED, code=code)


class ForbiddenException(AppException):
    def __init__(
        self,
        message: str = "You do not have permission to perform this action.",
        code: str = "FORBIDDEN",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message, status_code=status.HTTP_403_FORBIDDEN, code=code, extra=extra
        )


class ConflictException(AppException):
    def __init__(
        self,
        message: str = "Resource conflict.",
        code: str = "CONFLICT",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message, status_code=status.HTTP_409_CONFLICT, code=code, extra=extra
        )


class UnprocessableException(AppException):
    def __init__(
        self,
        message: str = "Validation failed.",
        code: str = "UNPROCESSABLE_ENTITY",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            code=code,
            extra=extra,
        )


class ExternalServiceException(AppException):
    def __init__(
        self,
        message: str = "External service unavailable.",
        status_code: int = status.HTTP_502_BAD_GATEWAY,
        code: str = "EXTERNAL_SERVICE_ERROR",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, status_code=status_code, code=code, extra=extra)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach centralized JSON exception handlers to the FastAPI app."""

    @app.exception_handler(AppException)
    async def handle_app_exception(_request: Request, exc: AppException) -> JSONResponse:
        payload: dict[str, Any] = {"detail": exc.message, "code": exc.code}
        if exc.extra:
            payload["meta"] = exc.extra
        return JSONResponse(status_code=exc.status_code, content=payload)

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "code": f"HTTP_{exc.status_code}"},
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = [
            {
                "field": ".".join(str(loc) for loc in err["loc"] if loc != "body"),
                "message": err["msg"],
                "type": err["type"],
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "detail": "Request validation failed.",
                "code": "VALIDATION_ERROR",
                "errors": errors,
            },
        )

    @app.exception_handler(IntegrityError)
    async def handle_integrity_error(_request: Request, exc: IntegrityError) -> JSONResponse:
        logger.warning("Database integrity error: %s", exc.orig)
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": "Database constraint violation or duplicate entry.",
                "code": "INTEGRITY_ERROR",
            },
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled server error: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "An internal server error occurred.",
                "code": "INTERNAL_SERVER_ERROR",
            },
        )
