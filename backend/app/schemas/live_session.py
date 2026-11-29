from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.live_session import LiveSessionStatus


class LiveSessionCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)


class LiveSessionResponse(BaseModel):
    id: UUID
    class_id: UUID
    lecture_id: Optional[UUID] = None
    room_name: str
    title: str
    status: LiveSessionStatus
    recording_path: Optional[str] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class LiveTokenResponse(BaseModel):
    token: str
    url: str
    room_name: str
    participant_name: str
    is_publisher: bool
    session_id: UUID
