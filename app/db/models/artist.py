from sqlalchemy import String, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Artist(Base):
    __tablename__ = "artists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    spotify_artist_id: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    genres: Mapped[list[str]] = mapped_column(JSON, default=list)

    tracks: Mapped[list["Track"]] = relationship("Track", back_populates="artist")  # type: ignore[name-defined]
