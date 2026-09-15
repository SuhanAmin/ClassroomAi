from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.api.deps import get_current_user, verify_class_access, get_current_user_or_token
from app.models.user import User, UserRole
from app.models.document import ProcessingStatus
from app.repositories.document_repo import DocumentRepository
from app.repositories.class_repo import ClassRepository
from app.schemas.document import DocumentResponse
from app.storage.factory import get_storage_service

router = APIRouter(tags=["Documents"])

ALLOWED_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                 "application/msword", "application/vnd.ms-powerpoint"}
ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".ppt", ".docx", ".doc"}


@router.post("/classes/{class_id}/documents", response_model=DocumentResponse)
async def upload_document(
    class_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Upload a document (PDF, PPT, DOCX) to a class."""
    # Validate file type
    import os
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise BadRequestException(f"File type {ext} not allowed. Allowed: {ALLOWED_EXTENSIONS}")

    # Save file
    storage = get_storage_service()
    import uuid
    safe_name = f"{uuid.uuid4()}{ext}"
    file_path = await storage.save_file(file=file, directory=f"documents/{class_id}", filename=safe_name)

    # Create DB record
    repo = DocumentRepository(db)
    doc = await repo.create(
        class_id=class_id,
        uploaded_by=current_user.id,
        filename=safe_name,
        original_filename=file.filename or "unknown",
        file_path=file_path,
        file_type=ext,
        file_size=file.size,
        processing_status=ProcessingStatus.PENDING,
    )

    # Trigger background processing
    if settings.USE_CELERY:
        try:
            from app.workers.document_processing_tasks import process_document
            process_document.delay(str(doc.id))
        except Exception:
            from app.workers.document_processing_tasks import process_document
            background_tasks.add_task(process_document, str(doc.id))
    else:
        from app.workers.document_processing_tasks import process_document
        background_tasks.add_task(process_document, str(doc.id))

    return DocumentResponse.model_validate(doc)


@router.get("/classes/{class_id}/documents", response_model=List[DocumentResponse])
async def list_documents(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """List all documents in a class."""
    repo = DocumentRepository(db)
    docs = await repo.get_by_class(class_id)
    return [DocumentResponse.model_validate(d) for d in docs]


@router.get("/documents/{document_id}/download")
async def download_document(
    document_id: UUID,
    token: str = None,
    current_user: User = Depends(get_current_user_or_token),
    db: AsyncSession = Depends(get_db),
):
    """Download a document file."""
    import os
    repo = DocumentRepository(db)
    doc = await repo.get_by_id(document_id)
    if not doc:
        raise NotFoundException("Document not found")

    file_path = os.path.normpath(doc.file_path)
    if not os.path.exists(file_path):
        raise NotFoundException("File not found on disk")

    return FileResponse(
        path=file_path,
        filename=doc.original_filename,
    )
