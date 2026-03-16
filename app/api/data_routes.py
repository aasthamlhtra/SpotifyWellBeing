from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_spotify_client
from app.db.models.listening_snapshot import SnapshotTrack
from app.db.models.user import User
from app.schemas.track_schema import (
    ArtistBase,
    ListeningFeatures,
    SnapshotHistoryResponse,
    SnapshotResponse,
    TrackResponse,
)
from app.services.feature_engineering import compute_preference_drift, engineer_features
from app.services.snapshot_service import create_snapshot, get_user_snapshots
from app.services.spotify_client import SpotifyClient

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/snapshot", response_model=SnapshotResponse, status_code=201)
async def take_snapshot(
    session: AsyncSession = Depends(get_db_session),
    client: SpotifyClient = Depends(get_spotify_client),
    current_user: User = Depends(get_current_user),
) -> SnapshotResponse:
    """Collect top tracks/artists from Spotify and persist a snapshot."""
    snapshot = await create_snapshot(session, current_user, client)

    tracks = [
        TrackResponse(
            id=link.track.id,
            spotify_track_id=link.track.spotify_track_id,
            name=link.track.name,
            popularity=link.track.popularity,
            artist=ArtistBase(
                spotify_artist_id=link.track.artist.spotify_artist_id,
                name=link.track.artist.name,
                genres=link.track.artist.genres or [],
            )
            if link.track.artist
            else None,
        )
        for link in sorted(snapshot.track_links, key=lambda l: l.rank)
    ]

    return SnapshotResponse(
        id=snapshot.id,
        snapshot_time=snapshot.snapshot_time,
        tracks=tracks,
    )


@router.get("/history", response_model=SnapshotHistoryResponse)
async def get_history(
    limit: int = Query(default=10, ge=1, le=50),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> SnapshotHistoryResponse:
    """Return a paginated list of past listening snapshots for the current user."""
    snapshots = await get_user_snapshots(session, current_user.id, limit=limit)

    snapshot_responses = []
    for snap in snapshots:
        tracks = [
            TrackResponse(
                id=link.track.id,
                spotify_track_id=link.track.spotify_track_id,
                name=link.track.name,
                popularity=link.track.popularity,
                artist=ArtistBase(
                    spotify_artist_id=link.track.artist.spotify_artist_id,
                    name=link.track.artist.name,
                    genres=link.track.artist.genres or [],
                )
                if link.track.artist
                else None,
            )
            for link in sorted(snap.track_links, key=lambda l: l.rank)
        ]
        snapshot_responses.append(
            SnapshotResponse(
                id=snap.id,
                snapshot_time=snap.snapshot_time,
                tracks=tracks,
            )
        )

    return SnapshotHistoryResponse(
        snapshots=snapshot_responses,
        total=len(snapshot_responses),
    )


@router.get("/features", response_model=ListeningFeatures)
async def get_features(
    client: SpotifyClient = Depends(get_spotify_client),
    current_user: User = Depends(get_current_user),
) -> ListeningFeatures:
    """Compute and return feature-engineered metrics for the current listening profile."""
    top_tracks = await client.get_top_tracks(limit=50)
    top_artists = await client.get_top_artists(limit=20)
    return engineer_features(top_tracks, top_artists)
