from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING, Any

from app.logging.factory import (
    ExceptionLogger,
    LoggerFactory,
    SerializerLogger,
    ViewLogger,
)

if TYPE_CHECKING:
    from rest_framework.serializers import BaseSerializer
    from rest_framework.views import APIView


class ViewLoggingMixin:
    @cached_property
    def log(self: APIView) -> ViewLogger:  # type: ignore[misc]
        return LoggerFactory.for_target(self)


class SerializerLoggingMixin:
    @cached_property
    def log(self: BaseSerializer[Any]) -> SerializerLogger:  # type: ignore[misc]
        return LoggerFactory.for_target(self)


class ExceptionLoggingMixin:
    @cached_property
    def log(self: BaseException) -> ExceptionLogger:  # type: ignore[misc]
        return LoggerFactory.for_target(self)
