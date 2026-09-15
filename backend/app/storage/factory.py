from app.storage.base import StorageBase
from app.core.config import settings


def get_storage_service() -> StorageBase:
    """Factory to get the configured storage service."""
    if settings.STORAGE_TYPE == "local":
        from app.storage.local_storage import LocalStorage
        return LocalStorage()
    # Future: elif settings.STORAGE_TYPE == "s3": return S3Storage()
    raise ValueError(f"Unknown storage type: {settings.STORAGE_TYPE}")
