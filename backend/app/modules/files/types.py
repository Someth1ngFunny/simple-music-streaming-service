from dataclasses import dataclass
from typing import Protocol

from app.infrastructure.db.models import File


@dataclass(frozen=True)
class AudioInfo:
    content_type: str
    extension: str
    duration_ms: int


class HasImage(Protocol):
    image_file_id: int | None
    image: File | None


@dataclass(frozen=True)
class StoredAudio:
    file: File
    duration_ms: int
