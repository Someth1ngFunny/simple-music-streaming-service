from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Identity, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base
from app.infrastructure.db.models.artist import Artist
from app.infrastructure.db.models.file import File


class Album(Base):
    __tablename__ = "albums"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    artist_id: Mapped[int] = mapped_column(
        ForeignKey("artists.id", ondelete="RESTRICT"), index=True
    )
    cover_file_id: Mapped[int | None] = mapped_column(
        ForeignKey("files.id", ondelete="SET NULL")
    )
    name: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    artist: Mapped[Artist] = relationship(lazy="raise")
    cover: Mapped[File | None] = relationship(lazy="raise")
