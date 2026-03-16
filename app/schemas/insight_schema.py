from pydantic import BaseModel
from datetime import datetime


class InsightBase(BaseModel):
    music_personality: str | None = None
    listening_patterns: str | None = None
    mood_indicators: str | None = None
    reflection: str | None = None


class InsightCreate(InsightBase):
    user_id: int


class InsightResponse(InsightBase):
    id: int
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class InsightHistoryResponse(BaseModel):
    insights: list[InsightResponse]
    total: int
