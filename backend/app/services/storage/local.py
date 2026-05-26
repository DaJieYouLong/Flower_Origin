from pathlib import Path

from app.core.config import Settings
from app.services.storage.base import StorageBackend


class LocalStorageBackend:
    def __init__(self, settings: Settings) -> None:
        self._root = Path(settings.storage_local_root).resolve()
        self._public_base = settings.storage_public_base_url.rstrip("/")

    def _path_for(self, key: str) -> Path:
        normalized = key.replace("\\", "/").lstrip("/")
        path = (self._root / normalized).resolve()
        if not str(path).startswith(str(self._root)):
            raise ValueError("invalid_object_key")
        return path

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        _ = content_type
        path = self._path_for(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    async def delete(self, key: str) -> None:
        path = self._path_for(key)
        if path.exists():
            path.unlink()

    def public_url(self, key: str) -> str:
        normalized = key.replace("\\", "/").lstrip("/")
        return f"{self._public_base}/{normalized}"


def get_storage_backend(settings: Settings) -> StorageBackend:
    backend = settings.storage_backend.lower()
    if backend == "local":
        return LocalStorageBackend(settings)
    raise ValueError(f"unsupported_storage_backend:{backend}")
