from collections.abc import Collection, Sequence

from sqlalchemy import Select, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.db.models import (
    Album,
    Track,
    TrackArtist,
    TrackFile,
    TrackStatus,
    track_genres,
)
from app.modules.tracks.types import GenreMatch, TrackFilters

LOAD_RELATIONS = (
    selectinload(Track.image),
    selectinload(Track.album).selectinload(Album.image),
    selectinload(Track.artists).selectinload(TrackArtist.artist),
    selectinload(Track.genres),
    selectinload(Track.files).selectinload(TrackFile.file),
)


def _filter_by_genres(
    query: Select[tuple[Track]], genre_ids: frozenset[int], match: GenreMatch
) -> Select[tuple[Track]]:
    if match == GenreMatch.ANY:
        return query.where(
            exists().where(
                track_genres.c.track_id == Track.id,
                track_genres.c.genre_id.in_(genre_ids),
            )
        )
    tracks_with_all = (
        select(track_genres.c.track_id)
        .where(track_genres.c.genre_id.in_(genre_ids))
        .group_by(track_genres.c.track_id)
        .having(func.count() == len(genre_ids))
    )
    return query.where(Track.id.in_(tracks_with_all))


class TrackRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(
        self, track_id: int, statuses: Collection[TrackStatus] | None = None
    ) -> Track | None:
        query = (
            select(Track)
            .where(Track.id == track_id)
            .options(*LOAD_RELATIONS)
            .execution_options(populate_existing=True)
        )
        if statuses is not None:
            query = query.where(Track.status.in_(statuses))
        return await self.session.scalar(query)

    async def list(
        self,
        filters: TrackFilters,
        statuses: Collection[TrackStatus] | None,
        limit: int,
        offset: int,
    ) -> Sequence[Track]:
        query = (
            select(Track)
            .options(*LOAD_RELATIONS)
            .order_by(Track.created_at.desc(), Track.id.desc())
            .limit(limit)
            .offset(offset)
        )
        if statuses is not None:
            query = query.where(Track.status.in_(statuses))
        if filters.artist_id is not None:
            query = query.where(Track.artists.any(TrackArtist.artist_id == filters.artist_id))
        if filters.album_id is not None:
            query = query.where(Track.album_id == filters.album_id)
        if filters.genre_ids:
            query = _filter_by_genres(query, filters.genre_ids, filters.genre_match)
        if filters.search:
            query = query.where(Track.name.icontains(filters.search, autoescape=True))
        return (await self.session.scalars(query)).all()

    async def add(self, track: Track) -> Track:
        self.session.add(track)
        await self.session.flush()
        return track

    async def delete(self, track: Track) -> None:
        await self.session.delete(track)
