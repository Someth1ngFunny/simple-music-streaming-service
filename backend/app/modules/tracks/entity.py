from datetime import datetime
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.infrastructure.db.models import ArtistRole, TrackStatus
from app.modules.files.entity import ImageUrl
from app.modules.genres.entity import GenreRead

TrackName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, max_length=5000)]


class TrackArtistIn(BaseModel):
    artist_id: int
    role: ArtistRole = ArtistRole.MAIN


class TrackArtistsMixin(BaseModel):
    @staticmethod
    def check_artists(artists: list[TrackArtistIn]) -> None:
        ids = [a.artist_id for a in artists]
        if len(ids) != len(set(ids)):
            raise ValueError("artists must not repeat")
        if not any(a.role == ArtistRole.MAIN for a in artists):
            raise ValueError("at least one main artist is required")


class TrackCreate(TrackArtistsMixin):
    name: TrackName
    description: Description | None = None
    album_id: int | None = None
    artists: list[TrackArtistIn] = Field(min_length=1)
    genre_ids: list[int] = []

    @model_validator(mode="after")
    def validate_artists(self) -> Self:
        self.check_artists(self.artists)
        return self


class TrackUpdate(TrackArtistsMixin):
    name: TrackName | None = None
    description: Description | None = None
    album_id: int | None = None
    artists: list[TrackArtistIn] | None = Field(default=None, min_length=1)
    genre_ids: list[int] | None = None

    @model_validator(mode="after")
    def validate_artists(self) -> Self:
        if self.artists is not None:
            self.check_artists(self.artists)
        return self


class TrackUploadForm(BaseModel):
    name: TrackName
    description: Description | None = None
    album_id: int | None = None
    main_artist_ids: list[int] = Field(min_length=1)
    featured_artist_ids: list[int] = []
    genre_ids: list[int] = []

    @model_validator(mode="after")
    def validate_artists(self) -> Self:
        ids = self.main_artist_ids + self.featured_artist_ids
        if len(ids) != len(set(ids)):
            raise ValueError("artists must not repeat")
        return self

    def to_create(self) -> TrackCreate:
        artists = [TrackArtistIn(artist_id=i, role=ArtistRole.MAIN) for i in self.main_artist_ids]
        artists += [
            TrackArtistIn(artist_id=i, role=ArtistRole.FEATURED) for i in self.featured_artist_ids
        ]
        return TrackCreate(
            name=self.name,
            description=self.description,
            album_id=self.album_id,
            artists=artists,
            genre_ids=self.genre_ids,
        )


class ArtistSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class AlbumSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    image_url: ImageUrl


class TrackArtistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    artist: ArtistSummary
    role: ArtistRole


class TrackSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    duration_ms: int


class TrackRead(TrackSummary):
    description: str | None
    image_url: ImageUrl
    status: TrackStatus
    album: AlbumSummary | None
    artists: list[TrackArtistRead]
    genres: list[GenreRead]
    created_at: datetime


class StreamUrl(BaseModel):
    url: str
    content_type: str
    expires_in_seconds: int
