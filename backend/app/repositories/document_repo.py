from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document, EmbeddingMetadata
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def __init__(self, session: AsyncSession):
        super().__init__(Document, session)

    async def get_by_class(self, class_id: UUID) -> List[Document]:
        result = await self.session.execute(
            select(Document)
            .where(Document.class_id == class_id)
            .order_by(Document.created_at.desc())
        )
        return list(result.scalars().all())


class EmbeddingRepository(BaseRepository[EmbeddingMetadata]):
    def __init__(self, session: AsyncSession):
        super().__init__(EmbeddingMetadata, session)

    async def get_by_class(self, class_id: UUID) -> List[EmbeddingMetadata]:
        result = await self.session.execute(
            select(EmbeddingMetadata)
            .where(EmbeddingMetadata.class_id == class_id)
            .order_by(EmbeddingMetadata.chunk_index)
        )
        return list(result.scalars().all())

    async def get_by_source(self, class_id: UUID, source_type: str, source_id: UUID) -> List[EmbeddingMetadata]:
        result = await self.session.execute(
            select(EmbeddingMetadata).where(
                EmbeddingMetadata.class_id == class_id,
                EmbeddingMetadata.source_type == source_type,
                EmbeddingMetadata.source_id == source_id,
            )
        )
        return list(result.scalars().all())
