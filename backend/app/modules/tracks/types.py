from dataclasses import dataclass, field
from enum import StrEnum


class GenreMatch(StrEnum):
    ANY = "any"
    ALL = "all"


@dataclass(frozen=True)
class TrackFilters:
    artist_id: int | None = None
    album_id: int | None = None
    genre_ids: frozenset[int] = field(default_factory=frozenset)
    genre_match: GenreMatch = GenreMatch.ANY
    search: str | None = None
