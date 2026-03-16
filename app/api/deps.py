from typing import AsyncGenerator

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.db.session import get_db
from app.db.models.user import User
from app.services.spotify_client import SpotifyClient


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db():
        yield session


async def get_spotify_token(
    spotify_access_token: str | None = Cookie(default=None),
) -> str:
    if not spotify_access_token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated. Visit /auth/login to connect Spotify.",
        )
    return spotify_access_token


async def get_spotify_client(
    token: str = Depends(get_spotify_token),
) -> SpotifyClient:
    return SpotifyClient(access_token=token)


async def get_current_user(
    token: str = Depends(get_spotify_token),
    session: AsyncSession = Depends(get_db_session),
) -> User:
    """
    Resolve the Spotify token → profile → DB user.
    Creates the user record on first login.
    """
    client = SpotifyClient(access_token=token)
    profile = await client.get_profile()

    spotify_id = profile.get("id")
    if not spotify_id:
        raise HTTPException(status_code=401, detail="Could not retrieve Spotify profile.")

    stmt = select(User).where(User.spotify_id == spotify_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            spotify_id=spotify_id,
            display_name=profile.get("display_name"),
            email=profile.get("email"),
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

    return user
