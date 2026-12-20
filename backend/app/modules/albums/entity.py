from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.artists.entity import ArtistRead

AlbumName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class AlbumCreate(BaseModel):
    artist_id: int
    name: AlbumName


class AlbumUpdate(BaseModel):
    artist_id: int | None = None
    name: AlbumName | None = None


class AlbumRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    artist: ArtistRead
    created_at: datetime
