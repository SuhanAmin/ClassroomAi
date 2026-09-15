from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from app.models.classroom import MemberStatus
from app.schemas.user import UserResponse


class ClassCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    subject: Optional[str] = None
    voice_profile: Optional[str] = "en-IN-PrabhatNeural"


class ClassUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None
    subject: Optional[str] = None
    is_active: Optional[bool] = None
    voice_profile: Optional[str] = None


class ClassResponse(BaseModel):
    id: UUID
    lecturer_id: UUID
    name: str
    description: Optional[str]
    subject: Optional[str]
    invite_code: Optional[str]
    is_active: bool
    voice_profile: Optional[str]
    created_at: datetime
    member_count: Optional[int] = 0
    lecture_count: Optional[int] = 0

    class Config:
        from_attributes = True


class ClassDetailResponse(ClassResponse):
    lecturer: Optional[UserResponse] = None


class ClassMemberResponse(BaseModel):
    id: UUID
    class_id: UUID
    student_id: UUID
    status: MemberStatus
    joined_at: datetime
    student: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class ClassJoinRequest(BaseModel):
    invite_code: str


class MemberActionRequest(BaseModel):
    status: MemberStatus


class InvitationResponse(BaseModel):
    id: UUID
    class_id: UUID
    code: str
    is_active: bool
    expires_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True
