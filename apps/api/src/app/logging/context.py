from __future__ import annotations

import logging
from contextvars import ContextVar
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class RequestContext:
    request_id: str | None = None
    method: str | None = None
    path: str | None = None
    user_id: str | None = None
    actor_role: str | None = None


_request_context: ContextVar[RequestContext] = ContextVar(
    "request_context",
    default=RequestContext(),
)


def set_request_context(ctx: RequestContext) -> None:
    _request_context.set(ctx)


def get_request_context() -> RequestContext:
    return _request_context.get()


def clear_request_context() -> None:
    _request_context.set(RequestContext())


class RequestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        ctx = get_request_context()
        for key, value in asdict(ctx).items():
            if not hasattr(record, key):
                setattr(record, key, value)
        return True
