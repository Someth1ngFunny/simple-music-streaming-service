from dataclasses import dataclass

from app.infrastructure.db.models import File


@dataclass(frozen=True)
class AudioInfo:
    content_type: str
    extension: str
    duration_ms: int


@dataclass(frozen=True)
class StoredAudio:
    file: File
    duration_ms: int
