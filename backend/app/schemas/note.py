from pydantic import BaseModel
from typing import Optional, List, Any
from uuid import UUID
from datetime import datetime


class NoteResponse(BaseModel):
    id: UUID
    lecture_id: UUID
    summary: Optional[str]
    structured_notes: Optional[Any]
    key_concepts: Optional[Any]
    quiz_questions: Optional[Any]
    is_published: bool
    pdf_path: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class NoteUpdate(BaseModel):
    summary: Optional[str] = None
    structured_notes: Optional[Any] = None
    key_concepts: Optional[Any] = None
    quiz_questions: Optional[Any] = None


class NotePublish(BaseModel):
    is_published: bool = True
