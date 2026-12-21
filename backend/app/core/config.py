"""Application settings, read from environment variables.

pydantic-settings matches env vars to fields case-insensitively
(POSTGRES_USER -> postgres_user) and converts types ("5432" -> 5432).
A missing required variable stops the app at startup with a clear error,
instead of failing later on the first request.
"""

from typing import Annotated, Literal

from pydantic import AfterValidator, SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str

    db_echo: bool = False
    db_pool_size: int = 5

    s3_endpoint: str
    s3_access_key: str
    s3_secret_key: SecretStr

    s3_public_endpoint: str | None = None
    s3_region: str = "us-east-1"
    s3_bucket: str = "tracks"
    s3_images_bucket: str = "images"

    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: SecretStr
    redis_db: int = 0
    redis_max_connections: int = 20

    session_ttl_days: int = 30
    session_cookie_secure: bool = True

    audio_max_size_mb: int = 200
    image_max_size_mb: int = 10

    frontend_url: Annotated[str, AfterValidator(lambda url: url.rstrip("/"))]


settings = Settings()
