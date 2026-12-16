from __future__ import annotations

import inspect
import logging
from typing import Any, TypedDict, Unpack


class BaseLogContext(TypedDict, total=False):
    entity: str
    entity_id: str
    action: str
    actor_id: str
    actor_role: str
    metadata: dict[str, Any]


class ErrorLogContext(BaseLogContext, total=False):
    error_code: str
    status_code: int
    field: str


class HttpLogContext(TypedDict, total=False):
    status_code: int
    duration_ms: float
    query_params: dict[str, Any]
    client_ip: str


class AppLogger:
    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger

    @classmethod
    def get_logger(cls, name: str | None = None) -> AppLogger:
        if name is None:
            frame = inspect.currentframe()
            caller = frame.f_back if frame is not None else None
            name = caller.f_globals.get("__name__", "app") if caller else "app"
        return cls(logging.getLogger(name))

    def debug(self, event: str, **context: Unpack[BaseLogContext]) -> None:
        self._log(logging.DEBUG, event, context)

    def info(self, event: str, **context: Unpack[BaseLogContext]) -> None:
        self._log(logging.INFO, event, context)

    def error(
        self,
        event: str,
        *,
        exc_info: bool | BaseException = False,
        **context: Unpack[ErrorLogContext],
    ) -> None:
        self._log(logging.ERROR, event, context, exc_info=exc_info)

    def exception(self, event: str, **context: Unpack[ErrorLogContext]) -> None:
        self._log(logging.ERROR, event, context, exc_info=True)

    def http_request(
        self,
        message: str,
        *,
        level: int = logging.INFO,
        **context: Unpack[HttpLogContext],
    ) -> None:
        self._log(level, message, context)

    def _log(
        self,
        level: int,
        message: str,
        context: BaseLogContext | ErrorLogContext | HttpLogContext,
        *,
        exc_info: bool | BaseException = False,
    ) -> None:
        if not self._logger.isEnabledFor(level):
            return
        self._logger.log(
            level,
            message,
            extra=dict(context),
            exc_info=exc_info,
            stacklevel=3,
        )
