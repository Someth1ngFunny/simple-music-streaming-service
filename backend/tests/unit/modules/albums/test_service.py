from unittest.mock import AsyncMock

import pytest

from app.infrastructure.db.models import Album, Artist
from app.modules.albums.entity import AlbumCreate, AlbumUpdate
from app.modules.albums.exceptions import AlbumNotFoundError
from app.modules.albums.repository import AlbumRepository
from app.modules.albums.service import AlbumService
from app.modules.artists.exceptions import ArtistNotFoundError
from app.modules.artists.service import ArtistService


@pytest.fixture
def service(session, files) -> AlbumService:
    service = AlbumService(session, files)
    service.albums = AsyncMock(spec=AlbumRepository)
    service.artists = AsyncMock(spec=ArtistService)
    return service


async def test_get_missing_album_raises(service):
    service.albums.get_by_id.return_value = None

    with pytest.raises(AlbumNotFoundError):
        await service.get(1)


async def test_create_with_unknown_artist_creates_nothing(service, session):
    service.artists.get.side_effect = ArtistNotFoundError

    with pytest.raises(ArtistNotFoundError):
        await service.create(AlbumCreate(artist_id=99, name="Album"))
    service.albums.add.assert_not_awaited()
    session.commit.assert_not_awaited()


async def test_create_attaches_artist(service):
    artist = Artist(id=1, name="Radiohead")
    service.artists.get.return_value = artist
    added = []
    service.albums.add.side_effect = lambda album: added.append(album) or album
    service.albums.get_by_id.side_effect = lambda album_id: added[0]

    album = await service.create(AlbumCreate(artist_id=1, name="OK Computer"))

    assert album.artist is artist


async def test_update_moves_album_to_other_artist(service):
    old, new = Artist(id=1, name="Old"), Artist(id=2, name="New")
    album = Album(id=1, name="Album", artist=old)
    service.albums.get_by_id.return_value = album
    service.artists.get.return_value = new

    await service.update(1, AlbumUpdate(artist_id=2))

    assert album.artist is new
    assert album.name == "Album"


async def test_delete_also_deletes_image_file(service, files, session):
    service.albums.get_by_id.return_value = Album(id=1, name="Album", image_file_id=7)

    await service.delete(1)

    session.commit.assert_awaited_once()
    files.delete.assert_awaited_once_with(7)


async def test_remove_image_detaches_file(service, files):
    album = Album(id=1, name="Album", image_file_id=7)
    service.albums.get_by_id.return_value = album

    await service.remove_image(1)

    files.detach_image.assert_awaited_once_with(album)
