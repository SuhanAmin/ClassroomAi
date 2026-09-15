from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.note import Note
from app.repositories.base import BaseRepository


class NoteRepository(BaseRepository[Note]):
    def __init__(self, session: AsyncSession):
        super().__init__(Note, session)

    async def get_by_lecture(self, lecture_id: UUID) -> Optional[Note]:
        result = await self.session.execute(
            select(Note).where(Note.lecture_id == lecture_id)
        )
        return result.scalar_one_or_none()
