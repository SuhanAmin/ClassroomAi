from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID
from app.core.database import get_db
from app.core.exceptions import NotFoundException, ForbiddenException
from app.api.deps import get_current_user, require_role, verify_class_access
from app.models.user import User, UserRole
from app.models.lecture import LectureStatus
from app.repositories.lecture_repo import LectureRepository
from app.repositories.class_repo import ClassRepository
from app.schemas.lecture import LectureCreate, LectureResponse, LectureDetailResponse, LectureStatusResponse
from app.storage.factory import get_storage_service
from app.core.config import settings

router = APIRouter(tags=["Lectures"])


@router.post("/classes/{class_id}/lectures", response_model=LectureResponse)
async def create_lecture(
    class_id: UUID,
    data: LectureCreate,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Create a new lecture entry (lecturer only)."""
    class_repo = ClassRepository(db)
    cls = await class_repo.get_by_id(class_id)
    if not cls or cls.lecturer_id != current_user.id:
        raise ForbiddenException("Not authorized for this class")

    repo = LectureRepository(db)
    lecture = await repo.create(
        class_id=class_id,
        title=data.title,
        description=data.description,
        status=LectureStatus.UPLOADING,
    )
    return LectureResponse.model_validate(lecture)


@router.get("/classes/{class_id}/lectures", response_model=List[LectureResponse])
async def list_lectures(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """List all lectures in a class."""
    repo = LectureRepository(db)
    lectures = await repo.get_by_class(class_id)
    return [LectureResponse.model_validate(l) for l in lectures]


@router.post("/lectures/{lecture_id}/upload-audio", response_model=LectureStatusResponse)
async def upload_audio(
    lecture_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Upload audio file for a lecture and trigger processing."""
    repo = LectureRepository(db)
    lecture = await repo.get_by_id(lecture_id)
    if not lecture:
        raise NotFoundException("Lecture not found")

    # Verify ownership
    class_repo = ClassRepository(db)
    cls = await class_repo.get_by_id(lecture.class_id)
    if not cls or cls.lecturer_id != current_user.id:
        raise ForbiddenException("Not authorized")

    # Save audio file
    storage = get_storage_service()
    audio_path = await storage.save_file(
        file=file,
        directory=f"audio/{lecture.class_id}",
        filename=f"{lecture_id}.webm",
    )

    # Update lecture
    await repo.update_by_id(lecture_id, audio_path=audio_path, status=LectureStatus.PROCESSING)

    # Trigger background processing
    if settings.USE_CELERY:
        try:
            from app.workers.transcription_tasks import process_lecture_audio
            process_lecture_audio.delay(str(lecture_id))
        except Exception:
            # Fallback to async background task
            from app.workers.transcription_tasks import process_lecture_audio_async
            background_tasks.add_task(process_lecture_audio_async, str(lecture_id))
    else:
        # Use async version so CPU-bound work runs in thread pool,
        # keeping the FastAPI event loop responsive
        from app.workers.transcription_tasks import process_lecture_audio_async
        background_tasks.add_task(process_lecture_audio_async, str(lecture_id))

    return LectureStatusResponse(
        lecture_id=lecture_id,
        status=LectureStatus.PROCESSING,
        message="Audio uploaded. Processing started.",
    )


@router.get("/lectures/{lecture_id}", response_model=LectureDetailResponse)
async def get_lecture(
    lecture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get lecture details with transcript."""
    repo = LectureRepository(db)
    lecture = await repo.get_with_transcript(lecture_id)
    if not lecture:
        raise NotFoundException("Lecture not found")

    return LectureDetailResponse(
        **{c.name: getattr(lecture, c.name) for c in lecture.__table__.columns},
        transcript_content=lecture.transcript.content if lecture.transcript else None,
        has_notes=lecture.notes is not None,
    )


@router.get("/lectures/{lecture_id}/status", response_model=LectureStatusResponse)
async def get_lecture_status(
    lecture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Poll lecture processing status."""
    repo = LectureRepository(db)
    lecture = await repo.get_by_id(lecture_id)
    if not lecture:
        raise NotFoundException("Lecture not found")

    messages = {
        LectureStatus.UPLOADING: "Waiting for audio upload...",
        LectureStatus.PROCESSING: "Processing audio with AI...",
        LectureStatus.COMPLETED: "Processing complete!",
        LectureStatus.FAILED: "Processing failed. Please try again.",
    }

    return LectureStatusResponse(
        lecture_id=lecture_id,
        status=lecture.status,
        message=messages.get(lecture.status, ""),
    )
