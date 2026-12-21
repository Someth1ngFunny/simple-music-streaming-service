import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse

log = logging.getLogger("app.requests")


def _route(request: Request) -> str:
    route = request.scope.get("route")
    return getattr(route, "path", request.url.path)


def _level(status_code: int) -> int:
    if status_code >= 500:
        return logging.ERROR
    if status_code >= 400:
        return logging.WARNING
    return logging.INFO


async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        elapsed = round((time.perf_counter() - started) * 1000)
        log.exception("%s %s 500 %dms", request.method, _route(request), elapsed)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    elapsed = round((time.perf_counter() - started) * 1000)
    message = f"{request.method} {_route(request)} {response.status_code} {elapsed}ms"
    error = getattr(request.state, "error", None)
    if error:
        message = f"{message} - {error}"
    log.log(_level(response.status_code), message)
    return response
