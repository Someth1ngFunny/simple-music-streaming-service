from app.core.exceptions import ConflictError, NotFoundError


class PlaylistNotFoundError(NotFoundError):
    message = "Playlist not found"


class TrackNotFoundError(NotFoundError):
    message = "Track not found"


class TrackAlreadyInPlaylistError(ConflictError):
    message = "Track is already in this playlist"


class TrackNotInPlaylistError(NotFoundError):
    message = "Track is not in this playlist"
