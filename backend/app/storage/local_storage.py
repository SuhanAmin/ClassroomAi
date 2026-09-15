import os
import aiofiles
from fastapi import UploadFile
from app.storage.base import StorageBase
from app.core.config import settings


class LocalStorage(StorageBase):
    """Local filesystem storage implementation."""

    def __init__(self, base_path: str = None):
        self.base_path = base_path or settings.STORAGE_BASE_PATH
        os.makedirs(self.base_path, exist_ok=True)

    def _full_path(self, path: str) -> str:
        return os.path.join(self.base_path, path)

    async def save_file(self, file: UploadFile, directory: str, filename: str) -> str:
        dir_path = self._full_path(directory)
        os.makedirs(dir_path, exist_ok=True)

        file_path = os.path.join(dir_path, filename)
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        return file_path

    async def read_file(self, path: str) -> bytes:
        async with aiofiles.open(path, "rb") as f:
            return await f.read()

    async def delete_file(self, path: str) -> bool:
        try:
            os.remove(path)
            return True
        except FileNotFoundError:
            return False

    async def file_exists(self, path: str) -> bool:
        return os.path.exists(path)
