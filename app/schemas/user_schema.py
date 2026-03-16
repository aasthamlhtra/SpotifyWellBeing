from pydantic import BaseModel
from datetime import datetime


class UserBase(BaseModel):
    spotify_id: str
    display_name: str | None = None
    email: str | None = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
