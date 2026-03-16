from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db_session, get_spotify_client
from app.db.models.insight import Insight
from app.db.models.user import User
from app.schemas.insight_schema import InsightHistoryResponse, InsightResponse
from app.services.insight_engine import get_insight_engine
from app.services.spotify_client import SpotifyClient

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/latest", response_model=InsightResponse)
async def get_latest_insight(
    session: AsyncSession = Depends(get_db_session),
    client: SpotifyClient = Depends(get_spotify_client),
    current_user: User = Depends(get_current_user),
) -> InsightResponse:
    """
    Generate a fresh LLM insight for the user's current listening profile
    and persist it to the database.
    """
    top_tracks = await client.get_top_tracks(limit=20)
    top_artists = await client.get_top_artists(limit=10)
    profile = await client.get_profile()

    user_data = {
        "user_name": profile.get("display_name", "Listener"),
        "top_tracks": top_tracks,
        "top_artists": top_artists,
    }

    engine = get_insight_engine()
    insight_dict = await engine.generate(user_data)

    insight = Insight(
        user_id=current_user.id,
        music_personality=insight_dict.get("music_personality"),
        listening_patterns=insight_dict.get("listening_patterns"),
        mood_indicators=insight_dict.get("mood_indicators"),
        reflection=insight_dict.get("reflection"),
    )
    session.add(insight)
    await session.commit()
    await session.refresh(insight)

    return InsightResponse.model_validate(insight)


@router.get("/history", response_model=InsightHistoryResponse)
async def get_insight_history(
    limit: int = Query(default=10, ge=1, le=50),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> InsightHistoryResponse:
    """Return past generated insights for the current user, newest first."""
    stmt = (
        select(Insight)
        .where(Insight.user_id == current_user.id)
        .order_by(Insight.created_at.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    insights = list(result.scalars().all())

    return InsightHistoryResponse(
        insights=[InsightResponse.model_validate(i) for i in insights],
        total=len(insights),
    )
