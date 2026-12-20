from app.core.exceptions import NotFoundError


class AlbumNotFoundError(NotFoundError):
    message = "Album not found"
