"""
Standalone script to run the recommendation pipeline for a user and persist results.

Usage:
    SPOTIFY_ACCESS_TOKEN=<token> python -m scripts.run_recommendation_job --user-id 1
"""

import asyncio
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import select

from app.db.models.recommendation import Recommendation
from app.db.models.track import Track
from app.db.models.user import User
from app.db.session import AsyncSessionLocal
from app.services.recommendation_engine import RecommendationEngine
from app.services.spotify_client import SpotifyClient


async def main(user_id: int, access_token: str, max_results: int = 10) -> None:
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.id == user_id)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        if user is None:
            print(f"User {user_id} not found.")
            return

        client = SpotifyClient(access_token=access_token)
        engine = RecommendationEngine()
        recs = await engine.recommend(client, max_results=max_results)

        if not recs:
            print("No recommendations generated.")
            return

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
                user_id=user.id,
                track_id=track.id,
                similarity_score=rec.get("score", 0.0),
            )
            session.add(recommendation)

        await session.commit()
        print(f"Persisted {len(recs)} recommendations for user {user_id}.")
        for i, r in enumerate(recs, 1):
            print(f"  {i:>2}. {r['track']} — {r['artist']}  [{r['score']:.3f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Spotify recommendation job.")
    parser.add_argument("--user-id", type=int, required=True)
    parser.add_argument("--max-results", type=int, default=10)
    args = parser.parse_args()

    token = os.environ.get("SPOTIFY_ACCESS_TOKEN", "")
    if not token:
        print("Error: SPOTIFY_ACCESS_TOKEN environment variable is required.")
        sys.exit(1)

    asyncio.run(main(args.user_id, token, args.max_results))
