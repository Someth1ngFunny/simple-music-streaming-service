from app.core.exceptions import NotFoundError


class TrackNotFoundError(NotFoundError):
    message = "Track not found"


class TrackAudioMissingError(NotFoundError):
    message = "Track has no audio file"
