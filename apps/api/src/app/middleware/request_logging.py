from __future__ import annotations

import logging
import time
from collections.abc import Callable
from uuid import uuid7

from django.http import HttpRequest, HttpResponse

from app.logging.context import (
    RequestContext,
    clear_request_context,
    set_request_context,
)
from app.logging.factory import LoggerFactory

logger = LoggerFactory.for_target("app.http")


class RequestLoggingMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = request.headers.get("X-Request-ID") or str(uuid7())
        start_time = time.perf_counter()

        set_request_context(
            RequestContext(
                request_id=request_id, method=request.method, path=request.path
            )
        )

        try:
            response = self.get_response(request)
        except Exception:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.exception(
                "http.unhandled_exception",
                status_code=500,
                metadata={"duration_ms": duration_ms},
            )
            clear_request_context()
            raise

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        level = (
            logging.ERROR
            if response.status_code >= 500
            else logging.WARNING
            if response.status_code >= 400
            else logging.INFO
        )

        logger._emit(
            level,
            f"HTTP {request.method} {request.path} -> {response.status_code}",
            {
                "status_code": response.status_code,
                "metadata": {"duration_ms": duration_ms},
            },
        )

        response["X-Request-ID"] = request_id
        clear_request_context()
        return response
