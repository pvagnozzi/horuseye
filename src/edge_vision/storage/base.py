# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Storage adapter contracts."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from edge_vision.types import DetectionArtifact


class StorageAdapter(ABC):
    """Persist detection artifacts on a backend."""

    @abstractmethod
    def store(self, artifact: DetectionArtifact) -> None:
        """Persist a detection artifact."""

    @abstractmethod
    def root_dir(self) -> Path:
        """Return backend root path representation."""

