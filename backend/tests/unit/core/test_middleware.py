import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exception_handlers import register_exception_handlers
from app.core.exceptions import NotFoundError
from app.core.middleware import log_requests


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    app.middleware("http")(log_requests)
    register_exception_handlers(app)

    @app.get("/items/{item_id}")
    async def get_item(item_id: int):
        if item_id == 0:
            raise NotFoundError("Item not found")
        if item_id == 13:
            raise RuntimeError("boom")
        return {"id": item_id}

    return TestClient(app)


@pytest.fixture
def app_log(caplog) -> pytest.LogCaptureFixture:
    caplog.set_level(logging.INFO, logger="app.requests")
    return caplog


def test_success_logs_route_template_without_params(client, app_log):
    client.get("/items/5?secret=x")

    [record] = app_log.records
    assert record.levelno == logging.INFO
    assert record.getMessage().startswith("GET /items/{item_id} 200 ")
    assert "secret" not in record.getMessage()


def test_app_error_logs_reason(client, app_log):
    response = client.get("/items/0")

    [record] = app_log.records
    assert response.status_code == 404
    assert record.levelno == logging.WARNING
    assert record.getMessage().endswith(" - Item not found")


def test_validation_error_logs_fields_only(client, app_log):
    response = client.get("/items/abc")

    [record] = app_log.records
    assert response.status_code == 422
    assert record.getMessage().endswith(" - Invalid fields: path.item_id")
    assert "abc" not in record.getMessage()


def test_unknown_route_logs_path(client, app_log):
    client.get("/missing")

    [record] = app_log.records
    assert record.getMessage().startswith("GET /missing 404 ")
    assert record.getMessage().endswith(" - Not Found")


def test_unexpected_error_returns_500_and_logs_traceback(client, app_log):
    response = client.get("/items/13")

    [record] = app_log.records
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert record.levelno == logging.ERROR
    assert record.exc_info[0] is RuntimeError
