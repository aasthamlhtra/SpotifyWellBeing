from sqlalchemy import ForeignKey, DateTime, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from app.db.base import Base


class ListeningSnapshot(Base):
    __tablename__ = "listening_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    snapshot_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="snapshots")  # type: ignore[name-defined]
    track_links: Mapped[list["SnapshotTrack"]] = relationship(
        "SnapshotTrack", back_populates="snapshot", cascade="all, delete-orphan"
    )


class SnapshotTrack(Base):
    __tablename__ = "snapshot_tracks"

    snapshot_id: Mapped[int] = mapped_column(
        ForeignKey("listening_snapshots.id"), primary_key=True
    )
    track_id: Mapped[int] = mapped_column(
        ForeignKey("tracks.id"), primary_key=True
    )
    rank: Mapped[int] = mapped_column(Integer, default=0)

    snapshot: Mapped["ListeningSnapshot"] = relationship(
        "ListeningSnapshot", back_populates="track_links"
    )
    track: Mapped["Track"] = relationship("Track", back_populates="snapshot_links")  # type: ignore[name-defined]
