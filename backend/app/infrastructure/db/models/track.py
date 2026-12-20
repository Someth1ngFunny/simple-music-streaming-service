from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    SmallInteger,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base, pg_enum
from app.infrastructure.db.models.album import Album
from app.infrastructure.db.models.artist import Artist
from app.infrastructure.db.models.file import File
from app.infrastructure.db.models.genre import Genre


class TrackStatus(StrEnum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class ArtistRole(StrEnum):
    MAIN = "main"
    FEATURED = "featured"


class TrackFileKind(StrEnum):
    ORIGINAL = "original"
    MP3_128 = "mp3_128"
    MP3_320 = "mp3_320"
    HLS = "hls"
    WAVEFORM = "waveform"


track_genres = Table(
    "track_genres",
    Base.metadata,
    Column("track_id", ForeignKey("tracks.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="RESTRICT"), primary_key=True, index=True),
)


class Track(Base):
    __tablename__ = "tracks"
    __table_args__ = (CheckConstraint("duration_ms > 0", name="duration_ms_positive"),)

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    album_id: Mapped[int | None] = mapped_column(
        ForeignKey("albums.id", ondelete="SET NULL"), index=True
    )
    uploaded_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    image_file_id: Mapped[int | None] = mapped_column(
        ForeignKey("files.id", ondelete="SET NULL")
    )
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    duration_ms: Mapped[int] = mapped_column(Integer)
    status: Mapped[TrackStatus] = mapped_column(
        pg_enum(TrackStatus, "track_status"), server_default=TrackStatus.UPLOADED.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    album: Mapped[Album | None] = relationship(lazy="raise")
    image: Mapped[File | None] = relationship(lazy="raise")
    artists: Mapped[list["TrackArtist"]] = relationship(
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="TrackArtist.position",
    )
    files: Mapped[list["TrackFile"]] = relationship(
        lazy="raise", cascade="all, delete-orphan", passive_deletes=True
    )
    genres: Mapped[list[Genre]] = relationship(
        secondary=track_genres, lazy="raise", passive_deletes=True, order_by=Genre.name
    )


class TrackArtist(Base):
    __tablename__ = "track_artists"

    track_id: Mapped[int] = mapped_column(
        ForeignKey("tracks.id", ondelete="CASCADE"), primary_key=True
    )
    artist_id: Mapped[int] = mapped_column(
        ForeignKey("artists.id", ondelete="RESTRICT"), primary_key=True, index=True
    )
    role: Mapped[ArtistRole] = mapped_column(
        pg_enum(ArtistRole, "artist_role"), server_default=ArtistRole.MAIN.value
    )
    position: Mapped[int] = mapped_column(SmallInteger, server_default="0")

    artist: Mapped[Artist] = relationship(lazy="raise")


class TrackFile(Base):
    __tablename__ = "track_files"

    track_id: Mapped[int] = mapped_column(
        ForeignKey("tracks.id", ondelete="CASCADE"), primary_key=True
    )
    kind: Mapped[TrackFileKind] = mapped_column(
        pg_enum(TrackFileKind, "track_file_kind"), primary_key=True
    )
    file_id: Mapped[int] = mapped_column(
        ForeignKey("files.id", ondelete="RESTRICT"), unique=True
    )

    file: Mapped[File] = relationship(lazy="raise")
