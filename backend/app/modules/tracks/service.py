from collections.abc import Sequence
from typing import BinaryIO

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import (
    Album,
    Artist,
    Track,
    TrackArtist,
    TrackFile,
    TrackFileKind,
    TrackStatus,
    User,
    UserRole,
)
from app.modules.albums.service import AlbumService
from app.modules.artists.service import ArtistService
from app.modules.files.service import DOWNLOAD_URL_TTL_SECONDS, FileService
from app.modules.genres.service import GenreService
from app.modules.tracks.entity import StreamUrl, TrackArtistIn, TrackCreate, TrackUpdate
from app.modules.tracks.exceptions import TrackAudioMissingError, TrackNotFoundError
from app.modules.tracks.repository import TrackRepository
from app.modules.tracks.types import TrackFilters

PUBLIC_STATUSES = (TrackStatus.READY,)


class TrackService:
    def __init__(self, session: AsyncSession, files: FileService) -> None:
        self.session = session
        self.tracks = TrackRepository(session)
        self.files = files
        self.artists = ArtistService(session, files)
        self.albums = AlbumService(session, files)
        self.genres = GenreService(session)

    async def get(self, user: User, track_id: int) -> Track:
        track = await self.tracks.get_by_id(track_id, self._visible_statuses(user))
        if track is None:
            raise TrackNotFoundError
        return track

    async def list(
        self, user: User, filters: TrackFilters, limit: int, offset: int
    ) -> Sequence[Track]:
        return await self.tracks.list(filters, self._visible_statuses(user), limit, offset)

    async def upload(self, admin: User, audio: BinaryIO, data: TrackCreate) -> Track:
        album = await self._album(data.album_id)
        artists = await self._artists(data.artists)
        genres = await self.genres.get_many(data.genre_ids)

        stored = await self.files.upload_audio(audio)
        file_id = stored.file.id
        try:
            track = Track(
                name=data.name,
                description=data.description,
                album=album,
                uploaded_by=admin.id,
                duration_ms=stored.duration_ms,
                status=TrackStatus.READY,
                artists=[
                    TrackArtist(artist=artists[a.artist_id], role=a.role, position=position)
                    for position, a in enumerate(data.artists)
                ],
                genres=list(genres),
                files=[TrackFile(kind=TrackFileKind.ORIGINAL, file=stored.file)],
            )
            await self.tracks.add(track)
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            await self.files.delete(file_id)
            raise
        return await self._reload(track.id)

    async def update(self, track_id: int, data: TrackUpdate) -> Track:
        track = await self._get_any(track_id)
        fields = data.model_fields_set

        if data.name is not None:
            track.name = data.name
        if "description" in fields:
            track.description = data.description
        if "album_id" in fields:
            track.album = await self._album(data.album_id)
        if data.artists is not None:
            self._set_artists(track, data.artists, await self._artists(data.artists))
        if data.genre_ids is not None:
            track.genres = list(await self.genres.get_many(data.genre_ids))

        await self.session.commit()
        return await self._reload(track_id)

    async def set_image(self, track_id: int, image: BinaryIO) -> Track:
        await self.files.attach_image(await self._get_any(track_id), image)
        return await self._reload(track_id)

    async def remove_image(self, track_id: int) -> Track:
        await self.files.detach_image(await self._get_any(track_id))
        return await self._reload(track_id)

    async def delete(self, track_id: int) -> None:
        track = await self._get_any(track_id)
        file_ids = [track_file.file_id for track_file in track.files]
        if track.image_file_id is not None:
            file_ids.append(track.image_file_id)
        await self.tracks.delete(track)
        await self.session.commit()
        for file_id in file_ids:
            await self.files.delete(file_id)

    async def stream_url(self, user: User, track_id: int) -> StreamUrl:
        track = await self.get(user, track_id)
        original = next((f for f in track.files if f.kind == TrackFileKind.ORIGINAL), None)
        if original is None:
            raise TrackAudioMissingError
        return StreamUrl(
            url=self.files.download_url(original.file),
            content_type=original.file.content_type,
            expires_in_seconds=DOWNLOAD_URL_TTL_SECONDS,
        )

    async def _get_any(self, track_id: int) -> Track:
        track = await self.tracks.get_by_id(track_id)
        if track is None:
            raise TrackNotFoundError
        return track

    async def _reload(self, track_id: int) -> Track:
        return await self._get_any(track_id)

    async def _album(self, album_id: int | None) -> Album | None:
        return None if album_id is None else await self.albums.get(album_id)

    async def _artists(self, links: Sequence[TrackArtistIn]) -> dict[int, Artist]:
        artists = await self.artists.get_many([a.artist_id for a in links])
        return {artist.id: artist for artist in artists}

    @staticmethod
    def _set_artists(track: Track, links: Sequence[TrackArtistIn], artists: dict[int, Artist]) -> None:
        current = {link.artist_id: link for link in track.artists}
        updated = []
        for position, link in enumerate(links):
            entry = current.get(link.artist_id) or TrackArtist(artist=artists[link.artist_id])
            entry.role = link.role
            entry.position = position
            updated.append(entry)
        track.artists = updated

    @staticmethod
    def _visible_statuses(user: User) -> tuple[TrackStatus, ...] | None:
        return None if user.role == UserRole.ADMIN else PUBLIC_STATUSES
