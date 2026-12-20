from sqlalchemy import Identity, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
