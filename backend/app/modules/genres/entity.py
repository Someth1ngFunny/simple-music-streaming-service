from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

GenreName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class GenreCreate(BaseModel):
    name: GenreName


class GenreUpdate(BaseModel):
    name: GenreName | None = None


class GenreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
