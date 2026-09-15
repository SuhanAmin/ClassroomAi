from pydantic import BaseModel, Field
from typing import Optional, List, Any
from uuid import UUID
from datetime import datetime
from app.models.lecture import LectureStatus


class LectureCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None


class LectureResponse(BaseModel):
    id: UUID
    class_id: UUID
    title: str
    description: Optional[str]
    status: LectureStatus
    duration_seconds: Optional[str]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class LectureDetailResponse(LectureResponse):
    transcript_content: Optional[str] = None
    has_notes: bool = False


class TranscriptResponse(BaseModel):
    id: UUID
    lecture_id: UUID
    content: str
    word_timestamps: Optional[Any]
    language: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class LectureStatusResponse(BaseModel):
    lecture_id: UUID
    status: LectureStatus
    message: str = ""
