from pydantic import BaseModel
from datetime import datetime


class ArtistBase(BaseModel):
    spotify_artist_id: str
    name: str
    genres: list[str] = []


class TrackBase(BaseModel):
    spotify_track_id: str
    name: str
    popularity: int = 0


class TrackResponse(TrackBase):
    id: int
    artist: ArtistBase | None = None

    model_config = {"from_attributes": True}


class SnapshotResponse(BaseModel):
    id: int
    snapshot_time: datetime
    tracks: list[TrackResponse] = []

    model_config = {"from_attributes": True}


class SnapshotHistoryResponse(BaseModel):
    snapshots: list[SnapshotResponse]
    total: int


class ListeningFeatures(BaseModel):
    genre_distribution: dict[str, float]
    artist_frequency: dict[str, int]
    listening_diversity_score: float
    genre_entropy: float
    top_genres: list[str]
    top_artists: list[str]
