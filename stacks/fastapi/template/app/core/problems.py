"""RFC 9457 Problem Details for every error response (GR-ERR-003, GR-ERR-004).

Every error is `application/problem+json` with `type`, `title` and `status`. A 422 adds
`errors[]` (one entry per invalid field, with a stable `code`); a 5xx carries only `type`,
`title`, `status` and `trace_id`, and the details go to the log.
"""

from __future__ import annotations

import logging
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import trace_id_var

MEDIA_TYPE = "application/problem+json"
logger = logging.getLogger(__name__)


class DomainError(Exception):
    """A rule of the domain refused the request; maps to a 4xx problem with a stable code."""

    status = HTTPStatus.CONFLICT

    def __init__(self, code: str, detail: str, status: HTTPStatus | None = None) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail
        if status is not None:
            self.status = status


def problem(status: int, *, detail: str | None = None, **extra: object) -> JSONResponse:
    phrase = HTTPStatus(status).phrase
    body: dict[str, Any] = {"type": "about:blank", "title": phrase, "status": status}
    if status >= 500:
        body["trace_id"] = trace_id_var.get()
    else:
        if detail is not None:
            body["detail"] = detail
        body.update(extra)
    return JSONResponse(body, status_code=status, media_type=MEDIA_TYPE)


async def _http_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    detail = exc.detail if isinstance(exc.detail, str) else None
    response = problem(exc.status_code, detail=detail)
    for name, value in (exc.headers or {}).items():
        response.headers[name] = value
    return response


async def _validation_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    errors = [
        {
            "pointer": "/" + "/".join(str(part) for part in error["loc"][1:]),
            "code": error["type"],
            "detail": error["msg"],
        }
        for error in exc.errors()
    ]
    return problem(422, detail="The request is not valid.", errors=errors)


async def _domain_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    return problem(int(exc.status), detail=exc.detail, code=exc.code)


async def _unexpected(_: Request, exc: Exception) -> JSONResponse:
    logger.error("unhandled_error", exc_info=exc)
    return problem(500)


def install(app: FastAPI) -> None:
    app.add_exception_handler(StarletteHTTPException, _http_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(DomainError, _domain_error)
    app.add_exception_handler(Exception, _unexpected)
