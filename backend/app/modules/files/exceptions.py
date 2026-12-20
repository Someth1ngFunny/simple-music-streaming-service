from app.core.exceptions import (
    ConflictError,
    NotFoundError,
    PayloadTooLargeError,
    UnsupportedMediaTypeError,
)


class FileRecordNotFoundError(NotFoundError):
    message = "File not found"


class FileAlreadyExistsError(ConflictError):
    message = "File already exists"


class FileTooLargeError(PayloadTooLargeError):
    message = "File is too large"


class NotImageError(UnsupportedMediaTypeError):
    message = "File is not a supported image (jpeg, png, webp)"


class NotAudioError(UnsupportedMediaTypeError):
    message = "File is not a supported audio format (mp3, flac, ogg, opus, wav)"
