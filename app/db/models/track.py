from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Track(Base):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    spotify_track_id: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    artist_id: Mapped[int | None] = mapped_column(ForeignKey("artists.id"), nullable=True)
    popularity: Mapped[int] = mapped_column(Integer, default=0)

    artist: Mapped["Artist | None"] = relationship("Artist", back_populates="tracks")  # type: ignore[name-defined]
    snapshot_links: Mapped[list["SnapshotTrack"]] = relationship(  # type: ignore[name-defined]
        "SnapshotTrack", back_populates="track"
    )
    recommendations: Mapped[list["Recommendation"]] = relationship(  # type: ignore[name-defined]
        "Recommendation", back_populates="track"
    )
