# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Local filesystem storage adapter."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from edge_vision.storage.base import StorageAdapter
from edge_vision.types import DetectionArtifact


class LocalStorageAdapter(StorageAdapter):
    """Store detection artifacts to local filesystem directories."""

    def __init__(self, root: Path | str) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)

    def store(self, artifact: DetectionArtifact) -> None:
        target_dir = self._root / artifact.source_id
        target_dir.mkdir(parents=True, exist_ok=True)

        if artifact.original_path is None:
            raise ValueError("original_path is required for local storage.")
        if artifact.annotated_path is None:
            raise ValueError("annotated_path is required for local storage.")

        self._copy_file(artifact.original_path, target_dir / artifact.original_path.name)
        self._copy_file(artifact.annotated_path, target_dir / artifact.annotated_path.name)

        if artifact.json_path is not None:
            self._copy_file(artifact.json_path, target_dir / artifact.json_path.name)
            return

        fallback_name = f"{artifact.timestamp_utc.replace(':', '-')}.json"
        (target_dir / fallback_name).write_text(
            json.dumps(artifact.metadata, indent=2),
            encoding="utf-8",
        )

    def root_dir(self) -> Path:
        return self._root

    @staticmethod
    def _copy_file(source: Path, destination: Path) -> None:
        if not source.exists():
            raise FileNotFoundError(f"Artifact file not found: {source}")
        shutil.copy2(source, destination)

