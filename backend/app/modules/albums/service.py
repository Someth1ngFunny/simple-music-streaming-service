from collections.abc import Sequence
from typing import BinaryIO

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import Album
from app.modules.albums.entity import AlbumCreate, AlbumUpdate
from app.modules.albums.exceptions import AlbumNotFoundError
from app.modules.albums.repository import AlbumRepository
from app.modules.artists.service import ArtistService
from app.modules.files.service import FileService


class AlbumService:
    def __init__(self, session: AsyncSession, files: FileService) -> None:
        self.session = session
        self.albums = AlbumRepository(session)
        self.artists = ArtistService(session, files)
        self.files = files

    async def get(self, album_id: int) -> Album:
        album = await self.albums.get_by_id(album_id)
        if album is None:
            raise AlbumNotFoundError
        return album

    async def list(
        self, artist_id: int | None, search: str | None, limit: int, offset: int
    ) -> Sequence[Album]:
        return await self.albums.list(artist_id, search, limit, offset)

    async def create(self, data: AlbumCreate) -> Album:
        artist = await self.artists.get(data.artist_id)
        album = await self.albums.add(Album(name=data.name, artist=artist))
        await self.session.commit()
        return await self.get(album.id)

    async def update(self, album_id: int, data: AlbumUpdate) -> Album:
        album = await self.get(album_id)
        if data.artist_id is not None:
            album.artist = await self.artists.get(data.artist_id)
        if data.name is not None:
            album.name = data.name
        await self.session.commit()
        return await self.get(album_id)

    async def set_image(self, album_id: int, image: BinaryIO) -> Album:
        await self.files.attach_image(await self.get(album_id), image)
        return await self.get(album_id)

    async def remove_image(self, album_id: int) -> Album:
        await self.files.detach_image(await self.get(album_id))
        return await self.get(album_id)

    async def delete(self, album_id: int) -> None:
        album = await self.get(album_id)
        image_id = album.image_file_id
        await self.albums.delete(album)
        await self.session.commit()
        if image_id is not None:
            await self.files.delete(image_id)
