import httpx
from fastapi import HTTPException

from app.config import settings


class SpotifyClient:
    """Async wrapper around the Spotify Web API."""

    def __init__(self, access_token: str) -> None:
        self._token = access_token
        self._base = settings.spotify_api_base_url
        self._headers = {"Authorization": f"Bearer {access_token}"}

    async def _get(self, path: str, params: dict | None = None) -> dict:
        url = f"{self._base}/{path.lstrip('/')}"
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(url, headers=self._headers, params=params or {})
        if r.status_code == 401:
            raise HTTPException(status_code=401, detail="Spotify token expired or invalid.")
        if r.status_code == 429:
            raise HTTPException(status_code=429, detail="Spotify rate limit reached.")
        if r.status_code != 200:
            return {}
        return r.json()

    async def get_profile(self) -> dict:
        return await self._get("me")

    async def get_top_tracks(self, limit: int = 50, time_range: str = "medium_term") -> list[dict]:
        data = await self._get(
            "me/top/tracks", {"limit": limit, "time_range": time_range}
        )
        return data.get("items", [])

    async def get_top_artists(self, limit: int = 20, time_range: str = "medium_term") -> list[dict]:
        data = await self._get(
            "me/top/artists", {"limit": limit, "time_range": time_range}
        )
        return data.get("items", [])

    async def search_tracks_by_genre(self, genre: str, limit: int = 20) -> list[dict]:
        data = await self._get(
            "search", {"q": f"genre:{genre}", "type": "track", "limit": limit}
        )
        return data.get("tracks", {}).get("items", [])

    async def get_artist_top_tracks(self, artist_id: str) -> list[dict]:
        data = await self._get(f"artists/{artist_id}/top-tracks")
        return data.get("tracks", [])
