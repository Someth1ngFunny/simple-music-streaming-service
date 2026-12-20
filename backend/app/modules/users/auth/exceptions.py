from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError


class NotAuthenticatedError(UnauthorizedError):
    message = "Not authenticated"


class InvalidCredentialsError(UnauthorizedError):
    message = "Invalid email or password"


class PermissionDeniedError(ForbiddenError):
    message = "Insufficient permissions"


class WrongPasswordError(ForbiddenError):
    message = "Wrong password"


class AlreadyAuthenticatedError(ConflictError):
    message = "Already authenticated"


class SessionNotFoundError(NotFoundError):
    message = "Session not found"
