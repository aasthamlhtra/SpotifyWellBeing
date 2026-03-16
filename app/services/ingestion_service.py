from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models.artist import Artist
from app.db.models.track import Track
from app.services.spotify_client import SpotifyClient


async def upsert_artist(session: AsyncSession, artist_data: dict) -> Artist:
    stmt = select(Artist).where(Artist.spotify_artist_id == artist_data["id"])
    result = await session.execute(stmt)
    artist = result.scalar_one_or_none()

    if artist is None:
        artist = Artist(
            spotify_artist_id=artist_data["id"],
            name=artist_data.get("name", "Unknown"),
            genres=artist_data.get("genres", []),
        )
        session.add(artist)
    else:
        artist.name = artist_data.get("name", artist.name)
        artist.genres = artist_data.get("genres", artist.genres)

    await session.flush()
    return artist


async def upsert_track(
    session: AsyncSession, track_data: dict, artist: Artist | None = None
) -> Track:
    stmt = select(Track).where(Track.spotify_track_id == track_data["id"])
    result = await session.execute(stmt)
    track = result.scalar_one_or_none()

    if track is None:
        track = Track(
            spotify_track_id=track_data["id"],
            name=track_data.get("name", "Unknown"),
            popularity=track_data.get("popularity", 0),
            artist_id=artist.id if artist else None,
        )
        session.add(track)
    else:
        track.popularity = track_data.get("popularity", track.popularity)

    await session.flush()
    return track


async def ingest_top_tracks_and_artists(
    session: AsyncSession,
    client: SpotifyClient,
) -> tuple[list[Track], list[Artist]]:
    """
    Pull top tracks and artists from Spotify, upsert into DB, and return ORM objects.
    """
    top_tracks_raw = await client.get_top_tracks(limit=50)
    top_artists_raw = await client.get_top_artists(limit=20)

    # Upsert artists first (tracks may reference them)
    artist_map: dict[str, Artist] = {}
    for a in top_artists_raw:
        artist = await upsert_artist(session, a)
        artist_map[a["id"]] = artist

    # Upsert tracks
    tracks: list[Track] = []
    for t in top_tracks_raw:
        primary_artist_data = (t.get("artists") or [{}])[0]
        artist = artist_map.get(primary_artist_data.get("id", ""))
        if artist is None and primary_artist_data.get("id"):
            artist = await upsert_artist(session, primary_artist_data)
        track = await upsert_track(session, t, artist)
        tracks.append(track)

    return tracks, list(artist_map.values())
