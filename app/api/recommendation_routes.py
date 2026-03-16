from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db_session, get_spotify_client
from app.db.models.recommendation import Recommendation
from app.db.models.track import Track
from app.db.models.user import User
from app.schemas.recommendation_schema import RecommendationItem, RecommendationResponse
from app.services.recommendation_engine import RecommendationEngine
from app.services.spotify_client import SpotifyClient

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

_engine = RecommendationEngine()


async def _persist_recommendations(
    session: AsyncSession,
    user_id: int,
    recs: list[dict],
) -> None:
    """Upsert track records and save recommendation rows."""
    for rec in recs:
        spotify_track_id = rec.get("spotify_track_id")
        if not spotify_track_id:
            continue

        stmt = select(Track).where(Track.spotify_track_id == spotify_track_id)
        result = await session.execute(stmt)
        track = result.scalar_one_or_none()

        if track is None:
            track = Track(
                spotify_track_id=spotify_track_id,
                name=rec.get("track", "Unknown"),
                popularity=rec.get("popularity", 0),
            )
            session.add(track)
            await session.flush()

        recommendation = Recommendation(
            user_id=user_id,
            track_id=track.id,
            similarity_score=rec.get("score", 0.0),
        )
        session.add(recommendation)

    await session.flush()


@router.get("", response_model=RecommendationResponse)
async def get_recommendations(
    max_results: int = Query(default=10, ge=1, le=50),
    session: AsyncSession = Depends(get_db_session),
    client: SpotifyClient = Depends(get_spotify_client),
    current_user: User = Depends(get_current_user),
) -> RecommendationResponse:
    """
    Run the ML recommendation pipeline and return ranked track suggestions.
    Results are also persisted to the database.
    """
    recs = await _engine.recommend(client, max_results=max_results)
    await _persist_recommendations(session, current_user.id, recs)

    items = [
        RecommendationItem(
            track=r["track"],
            artist=r["artist"],
            score=r["score"],
            popularity=r.get("popularity", 0),
            spotify_track_id=r.get("spotify_track_id"),
        )
        for r in recs
    ]

    return RecommendationResponse(
        user_id=current_user.id,
        recommendations=items,
        generated_at=datetime.now(tz=timezone.utc),
    )
