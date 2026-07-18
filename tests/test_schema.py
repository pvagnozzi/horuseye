# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for configuration schemas and overrides."""

from pathlib import Path

from edge_vision.config.schema import RootSettings


def test_root_settings_from_dict_parses_path_fields() -> None:
    settings = RootSettings.from_dict(
        {
            "app": {"detailed_logs": False},
            "tli": {"theme": "neon-night", "enable_emoji": False},
            "telemetry": {"enabled": True, "service_name": "edge-vision-test"},
            "yolo": {"model_cache_dir": "cache-dir"},
            "storage": {"local_dir": "store-dir"},
        }
    )

    assert settings.app.detailed_logs is False
    assert settings.tli.theme == "neon-night"
    assert settings.tli.enable_emoji is False
    assert settings.telemetry.enabled is True
    assert settings.telemetry.service_name == "edge-vision-test"
    assert settings.yolo.model_cache_dir == Path("cache-dir")
    assert settings.storage.local_dir == Path("store-dir")


def test_apply_overrides_updates_nested_values() -> None:
    settings = RootSettings()
    updated = settings.apply_overrides(
        {"app": {"mode": "cli"}, "storage": {"remote": {"enabled": True, "backend": "samba"}}}
    )

    assert updated.app.mode == "cli"
    assert updated.storage.remote.enabled is True
    assert updated.storage.remote.backend == "samba"


def test_to_dict_serializes_path_values_as_strings() -> None:
    settings = RootSettings()
    settings.storage.local_dir = Path("abc")
    settings.yolo.model_cache_dir = Path("def")

    payload = settings.to_dict()
    assert payload["storage"]["local_dir"] == "abc"
    assert payload["yolo"]["model_cache_dir"] == "def"
