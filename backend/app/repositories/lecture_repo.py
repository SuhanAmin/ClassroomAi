from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.lecture import Lecture, Transcript
from app.repositories.base import BaseRepository


class LectureRepository(BaseRepository[Lecture]):
    def __init__(self, session: AsyncSession):
        super().__init__(Lecture, session)

    async def get_by_class(self, class_id: UUID) -> List[Lecture]:
        result = await self.session.execute(
            select(Lecture)
            .where(Lecture.class_id == class_id)
            .order_by(Lecture.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_with_transcript(self, lecture_id: UUID) -> Optional[Lecture]:
        result = await self.session.execute(
            select(Lecture)
            .options(selectinload(Lecture.transcript), selectinload(Lecture.notes))
            .where(Lecture.id == lecture_id)
        )
        return result.scalar_one_or_none()


class TranscriptRepository(BaseRepository[Transcript]):
    def __init__(self, session: AsyncSession):
        super().__init__(Transcript, session)

    async def get_by_lecture(self, lecture_id: UUID) -> Optional[Transcript]:
        result = await self.session.execute(
            select(Transcript).where(Transcript.lecture_id == lecture_id)
        )
        return result.scalar_one_or_none()
