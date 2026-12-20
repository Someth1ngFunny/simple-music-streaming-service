from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import IntegrityError

from app.infrastructure.db.models import Artist
from app.modules.artists.entity import ArtistCreate
from app.modules.artists.exceptions import ArtistInUseError, ArtistNotFoundError
from app.modules.artists.repository import ArtistRepository
from app.modules.artists.service import ArtistService


@pytest.fixture
def service(session, files) -> ArtistService:
    service = ArtistService(session, files)
    service.artists = AsyncMock(spec=ArtistRepository)
    return service


async def test_get_missing_artist_raises(service):
    service.artists.get_by_id.return_value = None

    with pytest.raises(ArtistNotFoundError):
        await service.get(1)


async def test_get_many_ignores_duplicate_ids(service):
    service.artists.get_by_ids.return_value = [Artist(id=1, name="A"), Artist(id=2, name="B")]

    artists = await service.get_many([1, 2, 1])

    assert len(artists) == 2
    service.artists.get_by_ids.assert_awaited_once_with({1, 2})


async def test_get_many_with_missing_id_raises(service):
    service.artists.get_by_ids.return_value = [Artist(id=1, name="A")]

    with pytest.raises(ArtistNotFoundError):
        await service.get_many([1, 2])


async def test_create_commits(service, session):
    service.artists.add.side_effect = lambda artist: artist
    service.artists.get_by_id.side_effect = None
    service.artists.get_by_id.return_value = Artist(id=1, name="Radiohead")

    artist = await service.create(ArtistCreate(name="  Radiohead "))

    assert artist.name == "Radiohead"
    session.commit.assert_awaited_once()


@pytest.mark.parametrize(
    "constraint", ["fk_albums_artist_id_artists", "fk_track_artists_artist_id_artists"]
)
async def test_delete_artist_in_use_raises_conflict(service, session, integrity_error, constraint):
    service.artists.get_by_id.return_value = Artist(id=1, name="A")
    session.commit.side_effect = integrity_error(constraint)

    with pytest.raises(ArtistInUseError):
        await service.delete(1)
    session.rollback.assert_awaited_once()


async def test_delete_reraises_unknown_integrity_error(service, session, integrity_error):
    service.artists.get_by_id.return_value = Artist(id=1, name="A")
    session.commit.side_effect = integrity_error("something_else")

    with pytest.raises(IntegrityError):
        await service.delete(1)


async def test_delete_also_deletes_image_file(service, files, session):
    service.artists.get_by_id.return_value = Artist(id=1, name="A", image_file_id=7)

    await service.delete(1)

    session.commit.assert_awaited_once()
    files.delete.assert_awaited_once_with(7)


async def test_delete_in_use_keeps_image_file(service, files, session, integrity_error):
    service.artists.get_by_id.return_value = Artist(id=1, name="A", image_file_id=7)
    session.commit.side_effect = integrity_error("fk_albums_artist_id_artists")

    with pytest.raises(ArtistInUseError):
        await service.delete(1)
    files.delete.assert_not_awaited()


async def test_set_image_attaches_file_to_artist(service, files):
    artist = Artist(id=1, name="A")
    service.artists.get_by_id.return_value = artist
    image = object()

    await service.set_image(1, image)

    files.attach_image.assert_awaited_once_with(artist, image)
