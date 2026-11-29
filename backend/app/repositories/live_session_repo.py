from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.live_session import LiveSession, LiveSessionStatus
from app.repositories.base import BaseRepository


class LiveSessionRepository(BaseRepository[LiveSession]):
    def __init__(self, session: AsyncSession):
        super().__init__(LiveSession, session)

    async def get_active_by_class(self, class_id: UUID) -> Optional[LiveSession]:
        result = await self.session.execute(
            select(LiveSession)
            .where(
                LiveSession.class_id == class_id,
                LiveSession.status.in_([LiveSessionStatus.WAITING, LiveSessionStatus.ACTIVE]),
            )
            .order_by(LiveSession.created_at.desc())
        )
        return result.scalars().first()

    async def get_by_room_name(self, room_name: str) -> Optional[LiveSession]:
        result = await self.session.execute(
            select(LiveSession).where(LiveSession.room_name == room_name)
        )
        return result.scalar_one_or_none()

    async def get_by_class(self, class_id: UUID) -> List[LiveSession]:
        result = await self.session.execute(
            select(LiveSession)
            .where(LiveSession.class_id == class_id)
            .order_by(LiveSession.created_at.desc())
        )
        return list(result.scalars().all())
