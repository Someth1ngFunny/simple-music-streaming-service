from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.files.entity import ImageUrl

ArtistName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class ArtistCreate(BaseModel):
    name: ArtistName


class ArtistUpdate(BaseModel):
    name: ArtistName | None = None


class ArtistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    image_url: ImageUrl
    created_at: datetime
