from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

GroupName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class GroupCreate(BaseModel):
    name: GroupName


class GroupUpdate(BaseModel):
    name: GroupName | None = None


class GroupTrackAdd(BaseModel):
    track_id: int


class TrackSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    duration_ms: int


class GroupTrackRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    track: TrackSummary
    position: int
    added_at: datetime


class GroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime


class GroupDetail(GroupRead):
    tracks: list[GroupTrackRead]
