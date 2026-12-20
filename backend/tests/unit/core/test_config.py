import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_frontend_url_loses_trailing_slash(monkeypatch):
    monkeypatch.setenv("FRONTEND_URL", "https://music.example.com/")

    assert Settings().frontend_url == "https://music.example.com"


def test_frontend_url_is_required(monkeypatch):
    monkeypatch.delenv("FRONTEND_URL")

    with pytest.raises(ValidationError):
        Settings()
