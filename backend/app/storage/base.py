from abc import ABC, abstractmethod
from fastapi import UploadFile
from typing import Optional


class StorageBase(ABC):
    """Abstract storage interface. Swap local for S3 later."""

    @abstractmethod
    async def save_file(self, file: UploadFile, directory: str, filename: str) -> str:
        """Save file and return the path/key."""
        ...

    @abstractmethod
    async def read_file(self, path: str) -> bytes:
        """Read and return file bytes."""
        ...

    @abstractmethod
    async def delete_file(self, path: str) -> bool:
        """Delete a file. Returns True if deleted."""
        ...

    @abstractmethod
    async def file_exists(self, path: str) -> bool:
        """Check if a file exists."""
        ...
