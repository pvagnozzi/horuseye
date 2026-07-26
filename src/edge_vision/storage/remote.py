# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Remote and network-backed storage adapters."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from edge_vision.storage.base import StorageAdapter
from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.types import DetectionArtifact


class RemoteStorageAdapter(StorageAdapter):
    """Base class for remote storage providers."""

    _provider: ClassVar[str] = "remote"

    def __init__(self, destination: str) -> None:
        self._destination = destination

    def store(self, artifact: DetectionArtifact) -> None:
        _upload_via_http_api(self._destination, self._provider, artifact)

    def root_dir(self) -> Path:
        return Path("storage") / "remote" / self._provider


class SambaStorageAdapter(LocalStorageAdapter):
    """Samba adapter represented as a filesystem destination path."""

    def __init__(self, destination: str) -> None:
        super().__init__(Path(destination))


class GoogleDriveStorageAdapter(RemoteStorageAdapter):
    _provider: ClassVar[str] = "gdrive"


class OneDriveStorageAdapter(RemoteStorageAdapter):
    _provider: ClassVar[str] = "onedrive"


class AmazonDriveStorageAdapter(RemoteStorageAdapter):
    _provider: ClassVar[str] = "amazon"


def _upload_via_http_api(destination: str, provider: str, payload: DetectionArtifact) -> None:
    """Upload artifact metadata to a configured HTTP endpoint."""
    if not destination:
        raise ValueError("Remote destination endpoint is not configured.")

    try:
        import requests
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "requests is required for remote storage adapters. Install 'remote' extras."
        ) from exc

    body = {
        "provider": provider,
        "source_id": payload.source_id,
        "timestamp_utc": payload.timestamp_utc,
        "metadata": payload.metadata,
        "files": {
            "original_path": str(payload.original_path) if payload.original_path else None,
            "annotated_path": str(payload.annotated_path) if payload.annotated_path else None,
            "json_path": str(payload.json_path) if payload.json_path else None,
        },
    }
    response = requests.post(destination, json=body, timeout=30)
    response.raise_for_status()
