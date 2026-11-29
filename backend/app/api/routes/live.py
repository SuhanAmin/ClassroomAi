from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import NotFoundException, ForbiddenException
from app.api.deps import get_current_user, require_role, verify_class_access
from app.models.user import User, UserRole
from app.models.lecture import LectureStatus
from app.repositories.lecture_repo import LectureRepository
from app.repositories.live_session_repo import LiveSessionRepository
from app.schemas.live_session import LiveSessionCreate, LiveSessionResponse, LiveTokenResponse
from app.services.live_service import LiveService
from app.storage.factory import get_storage_service

router = APIRouter(tags=["Live Sessions"])


@router.post("/classes/{class_id}/live", response_model=LiveTokenResponse)
async def start_live_session(
    class_id: UUID,
    data: LiveSessionCreate,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Start or resume a live video conferencing session for a class (Lecturer only)."""
    service = LiveService(db)
    session, token = await service.create_session(class_id, data.title, current_user)

    return LiveTokenResponse(
        token=token,
        url=settings.LIVEKIT_URL,
        room_name=session.room_name,
        participant_name=current_user.full_name or current_user.email,
        is_publisher=True,
        session_id=session.id,
    )


@router.get("/classes/{class_id}/live/active", response_model=Optional[LiveSessionResponse])
async def get_active_live_session(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Check if there is an ongoing live session for the class."""
    service = LiveService(db)
    session = await service.get_active_session(class_id)
    if not session:
        return None
    return LiveSessionResponse.model_validate(session)


@router.post("/live/{session_id}/join", response_model=LiveTokenResponse)
async def join_live_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Join an ongoing live video conference session (Students & Lecturers)."""
    service = LiveService(db)
    session, token = await service.join_session(session_id, current_user)

    return LiveTokenResponse(
        token=token,
        url=settings.LIVEKIT_URL,
        room_name=session.room_name,
        participant_name=current_user.full_name or current_user.email,
        is_publisher=(current_user.role == UserRole.LECTURER),
        session_id=session.id,
    )


@router.post("/live/{session_id}/end", response_model=LiveSessionResponse)
async def end_live_session(
    session_id: UUID,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """End a live session and prepare a linked Lecture entry for recording processing."""
    service = LiveService(db)
    session = await service.end_session(session_id, current_user)
    return LiveSessionResponse.model_validate(session)


@router.post("/live/{session_id}/upload-recording")
async def upload_live_recording(
    session_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Upload recorded session audio/video from the browser and trigger AI note/transcription generation."""
    live_repo = LiveSessionRepository(db)
    session = await live_repo.get_by_id(session_id)
    if not session:
        raise NotFoundException("Live session not found")

    if not session.lecture_id:
        raise NotFoundException("No lecture linked to this live session yet. Please end the session first.")

    lecture_repo = LectureRepository(db)
    storage = get_storage_service()

    audio_path = await storage.save_file(
        file=file,
        directory=f"audio/{session.class_id}",
        filename=f"{session.lecture_id}.webm",
    )

    await lecture_repo.update_by_id(
        session.lecture_id,
        audio_path=audio_path,
        status=LectureStatus.PROCESSING,
    )
    await live_repo.update_by_id(
        session_id,
        recording_path=audio_path,
    )

    # Trigger processing pipeline
    if settings.USE_CELERY:
        try:
            from app.workers.transcription_tasks import process_lecture_audio
            process_lecture_audio.delay(str(session.lecture_id))
        except Exception:
            from app.workers.transcription_tasks import process_lecture_audio_async
            background_tasks.add_task(process_lecture_audio_async, str(session.lecture_id))
    else:
        from app.workers.transcription_tasks import process_lecture_audio_async
        background_tasks.add_task(process_lecture_audio_async, str(session.lecture_id))

    return {
        "message": "Live session recording uploaded and processing started.",
        "lecture_id": session.lecture_id,
        "status": "processing",
    }
