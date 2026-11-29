import time
import uuid
from datetime import datetime, timezone
from typing import Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.models.user import User, UserRole
from app.models.live_session import LiveSession, LiveSessionStatus
from app.models.lecture import Lecture, LectureStatus
from app.repositories.class_repo import ClassRepository, ClassMemberRepository
from app.repositories.live_session_repo import LiveSessionRepository
from app.repositories.lecture_repo import LectureRepository


def generate_livekit_token(
    room_name: str,
    participant_identity: str,
    participant_name: str,
    can_publish: bool = True,
) -> str:
    """Generate a signed JWT token for LiveKit room access."""
    # Attempt to use official livekit-api if installed
    try:
        from livekit import api
        token = (
            api.AccessToken(
                settings.LIVEKIT_API_KEY or "devkey",
                settings.LIVEKIT_API_SECRET or "secret",
            )
            .with_identity(participant_identity)
            .with_name(participant_name)
            .with_grants(
                api.VideoGrants(
                    room_join=True,
                    room=room_name,
                    can_publish=can_publish,
                    can_subscribe=True,
                    can_publish_data=True,
                )
            )
        )
        return token.to_jwt()
    except Exception:
        # Fallback to standard JWT generation conforming to LiveKit token spec
        from jose import jwt

        now = int(time.time())
        payload = {
            "iss": settings.LIVEKIT_API_KEY or "devkey",
            "sub": participant_identity,
            "name": participant_name,
            "nbf": now - 5,
            "exp": now + 24 * 3600,
            "video": {
                "room": room_name,
                "roomJoin": True,
                "canPublish": can_publish,
                "canSubscribe": True,
                "canPublishData": True,
            },
        }
        return jwt.encode(payload, settings.LIVEKIT_API_SECRET or "secret", algorithm="HS256")


class LiveService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.live_repo = LiveSessionRepository(db)
        self.class_repo = ClassRepository(db)
        self.member_repo = ClassMemberRepository(db)
        self.lecture_repo = LectureRepository(db)

    async def create_session(self, class_id: UUID, title: str, lecturer: User) -> Tuple[LiveSession, str]:
        """Lecturer creates a live video session for a classroom."""
        if lecturer.role != UserRole.LECTURER:
            raise ForbiddenException("Only lecturers can start a live class")

        cls = await self.class_repo.get_by_id(class_id)
        if not cls or cls.lecturer_id != lecturer.id:
            raise ForbiddenException("You are not the lecturer of this class")

        # Check if there is already an active session
        existing = await self.live_repo.get_active_by_class(class_id)
        if existing:
            # Re-use existing active session
            token = generate_livekit_token(
                room_name=existing.room_name,
                participant_identity=str(lecturer.id),
                participant_name=lecturer.full_name or lecturer.email,
                can_publish=True,
            )
            return existing, token

        # Generate unique room name
        room_name = f"class-{class_id}-{uuid.uuid4().hex[:8]}"

        session = await self.live_repo.create(
            class_id=class_id,
            room_name=room_name,
            title=title,
            status=LiveSessionStatus.ACTIVE,
            started_at=datetime.now(timezone.utc),
        )

        token = generate_livekit_token(
            room_name=room_name,
            participant_identity=str(lecturer.id),
            participant_name=lecturer.full_name or lecturer.email,
            can_publish=True,
        )

        return session, token

    async def get_active_session(self, class_id: UUID) -> Optional[LiveSession]:
        return await self.live_repo.get_active_by_class(class_id)

    async def join_session(self, session_id: UUID, user: User) -> Tuple[LiveSession, str]:
        """Student or Lecturer joins an active live session."""
        session = await self.live_repo.get_by_id(session_id)
        if not session:
            raise NotFoundException("Live session not found")

        if session.status not in (LiveSessionStatus.WAITING, LiveSessionStatus.ACTIVE):
            raise BadRequestException("This live session has already ended")

        # Verify membership
        cls = await self.class_repo.get_by_id(session.class_id)
        if not cls:
            raise NotFoundException("Associated class not found")

        is_lecturer = user.role == UserRole.LECTURER and cls.lecturer_id == user.id
        if not is_lecturer:
            is_member = await self.member_repo.is_member(cls.id, user.id)
            if not is_member:
                raise ForbiddenException("You are not enrolled in this class")

        token = generate_livekit_token(
            room_name=session.room_name,
            participant_identity=str(user.id),
            participant_name=user.full_name or user.email,
            can_publish=is_lecturer,  # Students can speak if permitted or view
        )

        return session, token

    async def end_session(self, session_id: UUID, lecturer: User) -> LiveSession:
        """End live session and create a corresponding lecture entry."""
        session = await self.live_repo.get_by_id(session_id)
        if not session:
            raise NotFoundException("Live session not found")

        cls = await self.class_repo.get_by_id(session.class_id)
        if not cls or cls.lecturer_id != lecturer.id:
            raise ForbiddenException("Only the lecturer can end the session")

        # Create Lecture record so downstream pipeline (transcription, notes, RAG) can pick it up
        lecture = await self.lecture_repo.create(
            class_id=session.class_id,
            title=session.title,
            description=f"Recorded from live class session on {session.created_at.strftime('%Y-%m-%d %H:%M') if session.created_at else ''}",
            status=LectureStatus.UPLOADING,
            started_at=session.started_at,
            ended_at=datetime.now(timezone.utc),
        )

        updated_session = await self.live_repo.update_by_id(
            session_id,
            status=LiveSessionStatus.ENDED,
            ended_at=datetime.now(timezone.utc),
            lecture_id=lecture.id,
        )

        return updated_session
