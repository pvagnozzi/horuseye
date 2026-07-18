# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for configuration persistence."""

from pathlib import Path

from edge_vision.config.manager import ConfigManager
from edge_vision.config.schema import RootSettings


def test_config_round_trip(tmp_path: Path) -> None:
    config_path = tmp_path / "settings.toml"
    manager = ConfigManager(config_path)
    settings = RootSettings()
    settings.camera.sources = ["0", "1"]
    settings.yolo.model_name = "yolo11n.pt"
    manager.save(settings)

    loaded = manager.load()
    assert loaded.camera.sources == ["0", "1"]
    assert loaded.yolo.model_name == "yolo11n.pt"
