from app.core.exceptions import ConflictError, NotFoundError


class UserNotFoundError(NotFoundError):
    message = "User not found"


class EmailAlreadyTakenError(ConflictError):
    message = "Email is already registered"
