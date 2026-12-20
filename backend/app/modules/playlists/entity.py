from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

PlaylistName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class PlaylistCreate(BaseModel):
    name: PlaylistName


class PlaylistUpdate(BaseModel):
    name: PlaylistName | None = None


class PlaylistTrackAdd(BaseModel):
    track_id: int


class TrackSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    duration_ms: int


class PlaylistTrackRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    track: TrackSummary
    position: int
    added_at: datetime


class PlaylistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime


class PlaylistDetail(PlaylistRead):
    tracks: list[PlaylistTrackRead]
