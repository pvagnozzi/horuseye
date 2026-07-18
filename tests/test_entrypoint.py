# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for package entrypoint bootstrap behavior."""

from pathlib import Path

from edge_vision.__main__ import _bootstrap_default_config
from edge_vision.config.manager import ConfigManager
from edge_vision.config.schema import RootSettings


def test_bootstrap_creates_default_config_and_saves_probe_results(
    monkeypatch,
    tmp_path: Path,
) -> None:
    config_path = tmp_path / "settings.toml"
    manager = ConfigManager(config_path)

    class _Source:
        source_ref = "1"

    monkeypatch.setattr(
        "edge_vision.__main__.CameraProbeService.probe",
        lambda *_args, **_kwargs: [_Source()],
    )

    settings = _bootstrap_default_config(manager)
    assert settings.camera.sources == ["1"]
    assert config_path.exists()


def test_bootstrap_loads_existing_config(tmp_path: Path) -> None:
    config_path = tmp_path / "settings.toml"
    manager = ConfigManager(config_path)
    saved = RootSettings()
    saved.camera.sources = ["2"]
    manager.save(saved)

    loaded = _bootstrap_default_config(manager)
    assert loaded.camera.sources == ["2"]
