from __future__ import annotations

from typing import Any

from rest_framework import status
from rest_framework.exceptions import APIException

from app.exceptions.constants import ErrorCode, ErrorMessage
from app.logging.mixins import ExceptionLoggingMixin


class BaseAPIException(ExceptionLoggingMixin, APIException):
    status_code: int = status.HTTP_400_BAD_REQUEST
    default_code: str = ErrorCode.BAD_REQUEST
    default_detail = ErrorMessage.BAD_REQUEST

    def __init__(
        self,
        detail: Any = None,
        *,
        code: ErrorCode | str | None = None,
        status_code: int | None = None,
        errors: dict[str, Any] | list[Any] | None = None,
        log_metadata: dict[str, Any] | None = None,
    ) -> None:
        resolved_detail = detail or self.default_detail
        resolved_code = str(code or self.default_code)

        if status_code is not None:
            self.status_code = status_code

        self.error_code: str = resolved_code
        self.errors: dict[str, Any] | list[Any] | None = errors

        super().__init__(detail=resolved_detail, code=resolved_code)

        self.log.raised(
            message=str(resolved_detail),
            error_code=resolved_code,
            status_code=self.status_code,
            **(log_metadata or {}),
        )


# --- Exceções HTTP / Infraestrutura ---


class BadRequestException(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = ErrorCode.BAD_REQUEST
    default_detail = ErrorMessage.BAD_REQUEST


class ValidationException(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = ErrorCode.VALIDATION_ERROR
    default_detail = ErrorMessage.VALIDATION_ERROR


class UnauthorizedException(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = ErrorCode.NOT_AUTHENTICATED
    default_detail = ErrorMessage.NOT_AUTHENTICATED


class InvalidCredentialsException(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = ErrorCode.AUTHENTICATION_FAILED
    default_detail = ErrorMessage.AUTHENTICATION_FAILED


class TokenExpiredException(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = ErrorCode.TOKEN_EXPIRED
    default_detail = ErrorMessage.TOKEN_EXPIRED


class ForbiddenException(BaseAPIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_code = ErrorCode.PERMISSION_DENIED
    default_detail = ErrorMessage.PERMISSION_DENIED


class NotFoundException(BaseAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_code = ErrorCode.NOT_FOUND
    default_detail = ErrorMessage.NOT_FOUND


class ConflictException(BaseAPIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = ErrorCode.CONFLICT
    default_detail = ErrorMessage.CONFLICT


class ResourceAlreadyExistsException(ConflictException):
    default_code = ErrorCode.RESOURCE_ALREADY_EXISTS
    default_detail = ErrorMessage.RESOURCE_ALREADY_EXISTS


# --- Exceções de Regra de Negócio ---


class BusinessRuleException(BaseAPIException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_code = ErrorCode.BUSINESS_RULE_VIOLATION
    default_detail = ErrorMessage.BUSINESS_RULE_VIOLATION


class InvalidStateTransitionException(BusinessRuleException):
    default_code = ErrorCode.INVALID_STATE_TRANSITION
    default_detail = ErrorMessage.INVALID_STATE_TRANSITION


class ExternalServiceException(BaseAPIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_code = ErrorCode.EXTERNAL_SERVICE_UNAVAILABLE
    default_detail = ErrorMessage.EXTERNAL_SERVICE_UNAVAILABLE
