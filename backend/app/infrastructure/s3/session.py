"""S3 connection: boto3 clients for the S3-compatible storage.

boto3 has no sessions in the DB sense: a client is a stateless HTTP client
with credentials. It is thread-safe and slow to create, so we make it once.

Two clients, because a signed URL contains the host it was signed for:
  s3_client          - backend -> storage inside Docker (http://s3:9000)
  s3_presign_client  - signs URLs for the browser (http://localhost:9000).
                       Signing is pure computation, no network call.

boto3 is synchronous. In an `async def` route wrap real network calls
(put_object, head_object, ...) in `await asyncio.to_thread(...)`,
otherwise they block the event loop. generate_presigned_url needs no wrapping.
"""

import boto3
from botocore.client import BaseClient
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import settings

_config = Config(
    signature_version="s3v4",
    s3={"addressing_style": "path"},
)


def _make_client(endpoint_url: str) -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key.get_secret_value(),
        config=_config,
    )


s3_client = _make_client(settings.s3_endpoint)
s3_presign_client = _make_client(settings.s3_public_endpoint or settings.s3_endpoint)


def ensure_bucket() -> None:
    """Create the bucket if it does not exist. Call once on app startup."""
    try:
        s3_client.head_bucket(Bucket=settings.s3_bucket)
    except ClientError as error:
        if error.response["Error"]["Code"] not in ("404", "NoSuchBucket"):
            raise
        s3_client.create_bucket(Bucket=settings.s3_bucket)
