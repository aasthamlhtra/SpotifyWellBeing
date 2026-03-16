from pydantic import BaseModel
from datetime import datetime


class RecommendationItem(BaseModel):
    track: str
    artist: str
    score: float
    popularity: int = 0
    spotify_track_id: str | None = None


class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: list[RecommendationItem]
    generated_at: datetime

    model_config = {"from_attributes": True}
