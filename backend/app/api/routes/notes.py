from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.exceptions import NotFoundException, ForbiddenException
from app.api.deps import get_current_user, require_role, get_current_user_or_token
from app.models.user import User, UserRole
from app.repositories.note_repo import NoteRepository
from app.repositories.lecture_repo import LectureRepository
from app.repositories.class_repo import ClassRepository
from app.schemas.note import NoteResponse, NoteUpdate

router = APIRouter(tags=["Notes"])


@router.get("/lectures/{lecture_id}/notes", response_model=NoteResponse)
async def get_notes(
    lecture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get generated notes for a lecture."""
    repo = NoteRepository(db)
    note = await repo.get_by_lecture(lecture_id)
    if not note:
        raise NotFoundException("Notes not yet generated for this lecture")
    return NoteResponse.model_validate(note)


@router.put("/lectures/{lecture_id}/notes", response_model=NoteResponse)
async def update_notes(
    lecture_id: UUID,
    data: NoteUpdate,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Edit generated notes (lecturer only)."""
    repo = NoteRepository(db)
    note = await repo.get_by_lecture(lecture_id)
    if not note:
        raise NotFoundException("Notes not found")

    updated = await repo.update_by_id(note.id, **data.model_dump(exclude_unset=True))
    return NoteResponse.model_validate(updated)


@router.post("/lectures/{lecture_id}/notes/publish")
async def publish_notes(
    lecture_id: UUID,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Publish notes so students can view them."""
    repo = NoteRepository(db)
    note = await repo.get_by_lecture(lecture_id)
    if not note:
        raise NotFoundException("Notes not found")

    await repo.update_by_id(note.id, is_published=True)
    return {"message": "Notes published successfully"}


@router.get("/lectures/{lecture_id}/notes/pdf")
async def download_pdf(
    lecture_id: UUID,
    token: str = None,
    current_user: User = Depends(get_current_user_or_token),
    db: AsyncSession = Depends(get_db),
):
    """Download lecture notes as PDF."""
    import os
    repo = NoteRepository(db)
    note = await repo.get_by_lecture(lecture_id)
    if not note or not note.pdf_path:
        raise NotFoundException("PDF not available")

    pdf_path = os.path.normpath(note.pdf_path)
    if not os.path.exists(pdf_path):
        raise NotFoundException("PDF file not found on disk")

    lecture_repo = LectureRepository(db)
    lecture = await lecture_repo.get_by_id(lecture_id)

    return FileResponse(
        path=pdf_path,
        filename=f"{lecture.title if lecture else 'notes'}.pdf",
        media_type="application/pdf",
    )
