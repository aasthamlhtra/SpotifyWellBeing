from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models.listening_snapshot import ListeningSnapshot, SnapshotTrack
from app.db.models.track import Track
from app.db.models.user import User
from app.services.ingestion_service import ingest_top_tracks_and_artists
from app.services.spotify_client import SpotifyClient


async def create_snapshot(
    session: AsyncSession,
    user: User,
    client: SpotifyClient,
) -> ListeningSnapshot:
    """Ingest current top tracks/artists and persist a timestamped snapshot."""

    tracks, _ = await ingest_top_tracks_and_artists(session, client)

    snapshot = ListeningSnapshot(user_id=user.id)
    session.add(snapshot)
    await session.flush()

    for rank, track in enumerate(tracks):
        link = SnapshotTrack(
            snapshot_id=snapshot.id,
            track_id=track.id,
            rank=rank,
        )
        session.add(link)

    await session.flush()
    return snapshot


async def get_user_snapshots(
    session: AsyncSession,
    user_id: int,
    limit: int = 10,
) -> list[ListeningSnapshot]:
    stmt = (
        select(ListeningSnapshot)
        .where(ListeningSnapshot.user_id == user_id)
        .options(
            selectinload(ListeningSnapshot.track_links).selectinload(SnapshotTrack.track)
        )
        .order_by(ListeningSnapshot.snapshot_time.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())
