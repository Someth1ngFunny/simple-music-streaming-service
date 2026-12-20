from app.core.exceptions import ConflictError, NotFoundError


class ArtistNotFoundError(NotFoundError):
    message = "Artist not found"


class ArtistInUseError(ConflictError):
    message = "Artist has albums or tracks and cannot be deleted"
