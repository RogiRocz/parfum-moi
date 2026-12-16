from __future__ import annotations

import inspect
import logging
from typing import Any, TypedDict, Unpack, overload

from rest_framework.serializers import BaseSerializer
from rest_framework.views import APIView


class LogPayload(TypedDict, total=False):
    entity: str
    entity_id: str
    action: str
    error_code: str
    status_code: int
    metadata: dict[str, Any]


class BaseLayerLogger:
    def __init__(
        self, logger: logging.Logger, default_extra: dict[str, Any] | None = None
    ) -> None:
        self._logger = logger
        self._default_extra = default_extra or {}

    def _emit(
        self,
        level: int,
        event: str,
        payload: LogPayload | None = None,
        *,
        exc_info: bool | BaseException = False,
    ) -> None:
        if not self._logger.isEnabledFor(level):
            return
        merged = {**self._default_extra, **(payload or {})}
        self._logger.log(level, event, extra=merged, exc_info=exc_info, stacklevel=3)

    def debug(self, event: str, **payload: Unpack[LogPayload]) -> None:
        self._emit(logging.DEBUG, event, payload)

    def info(self, event: str, **payload: Unpack[LogPayload]) -> None:
        self._emit(logging.INFO, event, payload)

    def warning(self, event: str, **payload: Unpack[LogPayload]) -> None:
        self._emit(logging.WARNING, event, payload)

    def error(
        self,
        event: str,
        *,
        exc_info: bool | BaseException = False,
        **payload: Unpack[LogPayload],
    ) -> None:
        self._emit(logging.ERROR, event, payload, exc_info=exc_info)

    def exception(self, event: str, **payload: Unpack[LogPayload]) -> None:
        self._emit(logging.ERROR, event, payload, exc_info=True)


class ViewLogger(BaseLayerLogger):
    def __init__(self, view: APIView) -> None:
        view_name = view.__class__.__name__
        logger = logging.getLogger(f"{view.__module__}.{view_name}")
        super().__init__(logger, default_extra={"layer": "view", "view": view_name})
        self._view = view

    def action_started(self, action: str, **metadata: Any) -> None:
        self._emit(
            logging.INFO,
            f"view.{action}.started",
            {"action": action, "metadata": self._extract_request_meta(metadata)},
        )

    def action_succeeded(
        self, action: str, entity_id: str | None = None, **metadata: Any
    ) -> None:
        payload: LogPayload = {
            "action": action,
            "metadata": self._extract_request_meta(metadata),
        }
        if entity_id:
            payload["entity_id"] = entity_id
        self._emit(logging.INFO, f"view.{action}.succeeded", payload)

    def _extract_request_meta(self, extra_meta: dict[str, Any]) -> dict[str, Any]:
        request = getattr(self._view, "request", None)
        if request is None:
            return extra_meta
        user = getattr(request, "user", None)
        user_id = (
            str(user.pk) if user and getattr(user, "is_authenticated", False) else None
        )
        return {
            "method": request.method,
            "path": request.path,
            "user_id": user_id,
            **extra_meta,
        }


class SerializerLogger(BaseLayerLogger):
    def __init__(self, serializer: BaseSerializer[Any]) -> None:
        serializer_name = serializer.__class__.__name__
        logger = logging.getLogger(f"{serializer.__module__}.{serializer_name}")
        super().__init__(
            logger,
            default_extra={"layer": "serializer", "serializer": serializer_name},
        )
        self._serializer = serializer

    def validation_failed(
        self,
        errors: dict[str, Any] | list[Any],
        *,
        error_code: str = "validation_error",
    ) -> None:
        self._emit(
            logging.WARNING,
            "serializer.validation_failed",
            {
                "error_code": error_code,
                "status_code": 400,
                "metadata": {"errors": errors},
            },
        )


class ExceptionLogger(BaseLayerLogger):
    def __init__(self, exc: BaseException) -> None:
        exc_name = exc.__class__.__name__
        logger = logging.getLogger(f"{exc.__module__}.{exc_name}")
        status_code = getattr(exc, "status_code", 500)
        error_code = getattr(exc, "default_code", "internal_error")
        super().__init__(
            logger,
            default_extra={
                "layer": "exception",
                "exception": exc_name,
                "status_code": status_code,
                "error_code": str(error_code),
            },
        )

    def raised(self, message: str | None = None, **metadata: Any) -> None:
        self._emit(
            logging.WARNING,
            message or "domain.exception_raised",
            {"metadata": metadata},
        )


class ServiceLogger(BaseLayerLogger):
    def __init__(self, name: str, layer: str = "service") -> None:
        super().__init__(logging.getLogger(name), default_extra={"layer": layer})

    def domain_event(
        self, entity: str, action: str, entity_id: str | None = None, **metadata: Any
    ) -> None:
        payload: LogPayload = {"entity": entity, "action": action, "metadata": metadata}
        if entity_id:
            payload["entity_id"] = entity_id
        self._emit(logging.INFO, f"{entity}.{action}", payload)


class LoggerFactory:
    @overload
    @classmethod
    def for_target(cls, target: APIView) -> ViewLogger: ...

    @overload
    @classmethod
    def for_target(cls, target: BaseSerializer[Any]) -> SerializerLogger: ...

    @overload
    @classmethod
    def for_target(cls, target: BaseException) -> ExceptionLogger: ...

    @overload
    @classmethod
    def for_target(cls, target: str | None = None) -> ServiceLogger: ...

    @classmethod
    def for_target(
        cls,
        target: APIView | BaseSerializer[Any] | BaseException | str | None = None,
    ) -> ViewLogger | SerializerLogger | ExceptionLogger | ServiceLogger:
        if isinstance(target, APIView):
            return ViewLogger(target)
        if isinstance(target, BaseSerializer):
            return SerializerLogger(target)
        if isinstance(target, BaseException):
            return ExceptionLogger(target)

        if isinstance(target, str):
            return ServiceLogger(target)

        frame = inspect.currentframe()
        caller = frame.f_back if frame is not None else None
        module_name = caller.f_globals.get("__name__", "app") if caller else "app"
        return ServiceLogger(module_name)
