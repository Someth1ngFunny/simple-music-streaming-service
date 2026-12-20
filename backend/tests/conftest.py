import os

os.environ.update(
    POSTGRES_USER="test",
    POSTGRES_PASSWORD="test",
    POSTGRES_DB="test",
    S3_ENDPOINT="http://s3.test",
    S3_ACCESS_KEY="test",
    S3_SECRET_KEY="test-secret",
    REDIS_PASSWORD="test",
    FRONTEND_URL="http://localhost:3000",
)
