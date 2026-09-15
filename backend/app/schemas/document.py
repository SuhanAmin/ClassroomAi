from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.document import ProcessingStatus


class DocumentResponse(BaseModel):
    id: UUID
    class_id: UUID
    uploaded_by: UUID
    filename: str
    original_filename: str
    file_type: str
    file_size: Optional[int]
    processing_status: ProcessingStatus
    created_at: datetime

    class Config:
        from_attributes = True
