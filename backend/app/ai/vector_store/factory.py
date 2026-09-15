from app.ai.vector_store.base import VectorStoreBase
from app.core.config import settings


def get_vector_store() -> VectorStoreBase:
    """Factory to get the configured vector store."""
    if settings.VECTOR_STORE_TYPE == "faiss":
        from app.ai.vector_store.faiss_store import FAISSStore
        return FAISSStore()
    # Future: elif settings.VECTOR_STORE_TYPE == "qdrant": ...
    raise ValueError(f"Unknown vector store type: {settings.VECTOR_STORE_TYPE}")
