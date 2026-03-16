"""
Standalone script to collect a listening snapshot for a user.

Usage:
    SPOTIFY_ACCESS_TOKEN=<token> python -m scripts.collect_snapshot --user-id 1
"""

import asyncio
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.session import AsyncSessionLocal
from app.db.models.user import User
from app.services.snapshot_service import create_snapshot
from app.services.spotify_client import SpotifyClient
from sqlalchemy import select


async def main(user_id: int, access_token: str) -> None:
    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.id == user_id)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        if user is None:
            print(f"User {user_id} not found.")
            return

        client = SpotifyClient(access_token=access_token)
        snapshot = await create_snapshot(session, user, client)
        await session.commit()
        print(f"Snapshot {snapshot.id} created at {snapshot.snapshot_time} for user {user_id}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect a Spotify listening snapshot.")
    parser.add_argument("--user-id", type=int, required=True)
    args = parser.parse_args()

    token = os.environ.get("SPOTIFY_ACCESS_TOKEN", "")
    if not token:
        print("Error: SPOTIFY_ACCESS_TOKEN environment variable is required.")
        sys.exit(1)

    asyncio.run(main(args.user_id, token))
