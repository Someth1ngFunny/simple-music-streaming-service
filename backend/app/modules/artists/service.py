from collections.abc import Collection, Sequence
from typing import BinaryIO

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import Artist
from app.modules.artists.entity import ArtistCreate, ArtistUpdate
from app.modules.artists.exceptions import ArtistInUseError, ArtistNotFoundError
from app.modules.artists.repository import ArtistRepository
from app.modules.files.service import FileService

ARTIST_REFERENCES = {"fk_albums_artist_id_artists", "fk_track_artists_artist_id_artists"}


class ArtistService:
    def __init__(self, session: AsyncSession, files: FileService) -> None:
        self.session = session
        self.artists = ArtistRepository(session)
        self.files = files

    async def get(self, artist_id: int) -> Artist:
        artist = await self.artists.get_by_id(artist_id)
        if artist is None:
            raise ArtistNotFoundError
        return artist

    async def get_many(self, artist_ids: Collection[int]) -> Sequence[Artist]:
        unique_ids = set(artist_ids)
        artists = await self.artists.get_by_ids(unique_ids)
        if len(artists) != len(unique_ids):
            raise ArtistNotFoundError
        return artists

    async def list(self, search: str | None, limit: int, offset: int) -> Sequence[Artist]:
        return await self.artists.list(search, limit, offset)

    async def create(self, data: ArtistCreate) -> Artist:
        artist = await self.artists.add(Artist(name=data.name))
        await self.session.commit()
        return await self.get(artist.id)

    async def update(self, artist_id: int, data: ArtistUpdate) -> Artist:
        artist = await self.get(artist_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(artist, field, value)
        await self.session.commit()
        return artist

    async def set_image(self, artist_id: int, image: BinaryIO) -> Artist:
        await self.files.attach_image(await self.get(artist_id), image)
        return await self.get(artist_id)

    async def remove_image(self, artist_id: int) -> Artist:
        await self.files.detach_image(await self.get(artist_id))
        return await self.get(artist_id)

    async def delete(self, artist_id: int) -> None:
        artist = await self.get(artist_id)
        image_id = artist.image_file_id
        await self.artists.delete(artist)
        try:
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            if violated_constraint(error) in ARTIST_REFERENCES:
                raise ArtistInUseError from error
            raise
        if image_id is not None:
            await self.files.delete(image_id)
