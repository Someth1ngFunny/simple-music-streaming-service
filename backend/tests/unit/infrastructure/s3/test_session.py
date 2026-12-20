import json
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from app.infrastructure.s3 import session as s3_session


@pytest.fixture
def s3(monkeypatch) -> MagicMock:
    client = MagicMock()
    monkeypatch.setattr(s3_session, "s3_client", client)
    return client


def not_found() -> ClientError:
    return ClientError({"Error": {"Code": "404"}}, "HeadBucket")


def test_public_url_is_path_style(monkeypatch):
    monkeypatch.setattr(s3_session.settings, "s3_public_endpoint", "http://localhost:9000")

    assert s3_session.public_object_url("images", "a.png") == "http://localhost:9000/images/a.png"


def test_missing_bucket_is_created(s3):
    s3.head_bucket.side_effect = not_found()

    s3_session.ensure_bucket("tracks")

    s3.create_bucket.assert_called_once_with(Bucket="tracks")
    s3.put_bucket_policy.assert_not_called()


def test_public_bucket_allows_anonymous_reads_only(s3):
    s3_session.ensure_bucket("images", public_read=True)

    statement = json.loads(s3.put_bucket_policy.call_args.kwargs["Policy"])["Statement"][0]
    assert statement["Action"] == ["s3:GetObject"]
    assert statement["Resource"] == ["arn:aws:s3:::images/*"]
    s3.create_bucket.assert_not_called()


def test_other_errors_are_not_swallowed(s3):
    s3.head_bucket.side_effect = ClientError({"Error": {"Code": "403"}}, "HeadBucket")

    with pytest.raises(ClientError):
        s3_session.ensure_bucket("tracks")
