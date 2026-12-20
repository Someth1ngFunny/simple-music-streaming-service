from app.core.exceptions import ConflictError, NotFoundError


class GenreNotFoundError(NotFoundError):
    message = "Genre not found"


class GenreAlreadyExistsError(ConflictError):
    message = "Genre with this name already exists"


class GenreInUseError(ConflictError):
    message = "Genre is used by tracks and cannot be deleted"
