# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""YOLO model cache and download management."""

from __future__ import annotations

import logging
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import urlretrieve

from edge_vision.config.schema import YoloSettings


class ModelManager:
    """Ensure the requested YOLO model is available locally."""

    def __init__(self, settings: YoloSettings) -> None:
        self._settings = settings
        self._logger = logging.getLogger(self.__class__.__name__)

    def ensure_model(self, model_name: str | None = None) -> Path:
        selected_model = model_name or self._settings.model_name
        self._settings.model_cache_dir.mkdir(parents=True, exist_ok=True)
        model_path = self._settings.model_cache_dir / selected_model
        if model_path.exists():
            return model_path

        base_url = self._settings.model_base_url.rstrip("/") + "/"
        model_url = urljoin(base_url, selected_model)
        self._logger.info("Downloading YOLO model '%s' from %s.", selected_model, model_url)
        try:
            urlretrieve(model_url, model_path)
        except OSError as exc:
            raise RuntimeError(f"Failed to download YOLO model from {model_url}.") from exc
        return model_path
