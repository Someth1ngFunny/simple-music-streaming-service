from typing import Annotated

from pydantic import BeforeValidator, Field

from app.infrastructure.db.models import File
from app.infrastructure.s3.session import public_object_url


def _public_url(file: File | None) -> str | None:
    return None if file is None else public_object_url(file.bucket, file.key)


ImageUrl = Annotated[str | None, Field(validation_alias="image"), BeforeValidator(_public_url)]
