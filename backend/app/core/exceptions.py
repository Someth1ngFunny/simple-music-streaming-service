class AppError(Exception):
    message = "Application error"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)


class UnauthorizedError(AppError):
    message = "Not authenticated"


class ForbiddenError(AppError):
    message = "Forbidden"


class NotFoundError(AppError):
    message = "Not found"


class ConflictError(AppError):
    message = "Conflict"


class PayloadTooLargeError(AppError):
    message = "Payload too large"


class UnsupportedMediaTypeError(AppError):
    message = "Unsupported media type"
