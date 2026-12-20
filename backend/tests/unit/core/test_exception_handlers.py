import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exception_handlers import register_exception_handlers
from app.core.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    PayloadTooLargeError,
    UnauthorizedError,
    UnsupportedMediaTypeError,
)


class CustomNotFoundError(NotFoundError):
    message = "Custom thing not found"


ERRORS = {
    "unauthorized": (UnauthorizedError, 401),
    "forbidden": (ForbiddenError, 403),
    "not-found": (NotFoundError, 404),
    "conflict": (ConflictError, 409),
    "too-large": (PayloadTooLargeError, 413),
    "media": (UnsupportedMediaTypeError, 415),
    "subclass": (CustomNotFoundError, 404),
    "base": (AppError, 400),
}


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/{name}")
    async def raise_error(name: str):
        raise ERRORS[name][0]

    return TestClient(app)


@pytest.mark.parametrize("name", ERRORS)
def test_error_maps_to_status_code(client, name):
    error, status_code = ERRORS[name]

    response = client.get(f"/{name}")

    assert response.status_code == status_code
    assert response.json() == {"detail": error.message}


def test_custom_message_is_returned():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/")
    async def raise_error():
        raise ConflictError("Something specific")

    assert TestClient(app).get("/").json() == {"detail": "Something specific"}
