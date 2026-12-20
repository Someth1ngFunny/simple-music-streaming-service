from app.core.exceptions import ConflictError, NotFoundError


class GroupNotFoundError(NotFoundError):
    message = "Group not found"


class TrackNotFoundError(NotFoundError):
    message = "Track not found"


class TrackAlreadyInGroupError(ConflictError):
    message = "Track is already in this group"


class TrackNotInGroupError(NotFoundError):
    message = "Track is not in this group"
