from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from app.core.database import get_db
from app.api.deps import verify_class_access, require_role
from app.models.user import User, UserRole
from app.models.classroom import ClassMember, MemberStatus
from app.models.lecture import Lecture, LectureStatus
from app.models.document import Document
from app.models.chat import ChatSession, ChatMessage

router = APIRouter(prefix="/classes/{class_id}/analytics", tags=["Analytics"])


@router.get("")
async def get_class_analytics(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Get analytics for a class."""
    # Member stats
    total_members = await db.scalar(
        select(func.count(ClassMember.id)).where(
            ClassMember.class_id == class_id,
            ClassMember.status == MemberStatus.APPROVED,
        )
    ) or 0

    pending_members = await db.scalar(
        select(func.count(ClassMember.id)).where(
            ClassMember.class_id == class_id,
            ClassMember.status == MemberStatus.PENDING,
        )
    ) or 0

    # Lecture stats
    total_lectures = await db.scalar(
        select(func.count(Lecture.id)).where(Lecture.class_id == class_id)
    ) or 0

    completed_lectures = await db.scalar(
        select(func.count(Lecture.id)).where(
            Lecture.class_id == class_id,
            Lecture.status == LectureStatus.COMPLETED,
        )
    ) or 0

    # Document stats
    total_documents = await db.scalar(
        select(func.count(Document.id)).where(Document.class_id == class_id)
    ) or 0

    # Chat stats
    total_chat_sessions = await db.scalar(
        select(func.count(ChatSession.id)).where(ChatSession.class_id == class_id)
    ) or 0

    total_messages = await db.scalar(
        select(func.count(ChatMessage.id))
        .join(ChatSession)
        .where(ChatSession.class_id == class_id)
    ) or 0

    return {
        "members": {"total": total_members, "pending": pending_members},
        "lectures": {"total": total_lectures, "completed": completed_lectures},
        "documents": {"total": total_documents},
        "chat": {"sessions": total_chat_sessions, "messages": total_messages},
    }
