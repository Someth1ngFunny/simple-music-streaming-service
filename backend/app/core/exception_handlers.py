from fastapi import FastAPI, Request
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    PayloadTooLargeError,
    UnauthorizedError,
    UnsupportedMediaTypeError,
)

STATUS_CODES: dict[type[AppError], int] = {
    UnauthorizedError: 401,
    ForbiddenError: 403,
    NotFoundError: 404,
    ConflictError: 409,
    PayloadTooLargeError: 413,
    UnsupportedMediaTypeError: 415,
}


async def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    status_code = next(
        (STATUS_CODES[cls] for cls in type(error).__mro__ if cls in STATUS_CODES),
        400,
    )
    request.state.error = str(error)
    return JSONResponse(status_code=status_code, content={"detail": str(error)})


async def handle_http_error(request: Request, error: HTTPException) -> Response:
    request.state.error = str(error.detail)
    return await http_exception_handler(request, error)


async def handle_validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    fields = ", ".join(".".join(map(str, item["loc"])) for item in error.errors())
    request.state.error = f"Invalid fields: {fields}"
    return await request_validation_exception_handler(request, error)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(HTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
