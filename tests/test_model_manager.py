# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for YOLO model manager."""

from pathlib import Path

from edge_vision.config.schema import YoloSettings
from edge_vision.pipeline.model_manager import ModelManager


def test_ensure_model_returns_existing_file(tmp_path: Path) -> None:
    model_name = "x.pt"
    model_path = tmp_path / model_name
    model_path.write_text("ok", encoding="utf-8")
    manager = ModelManager(
        YoloSettings(model_name=model_name, model_cache_dir=tmp_path),
    )

    selected = manager.ensure_model()
    assert selected == model_path


def test_ensure_model_downloads_missing_file(
    tmp_path: Path,
    monkeypatch,
) -> None:
    model_name = "missing.pt"
    settings = YoloSettings(
        model_name=model_name,
        model_cache_dir=tmp_path,
        model_base_url="https://models.example/yolo",
    )
    manager = ModelManager(settings)
    calls: list[tuple[str, Path]] = []

    def fake_urlretrieve(url: str, output: Path) -> None:
        calls.append((url, output))
        output.write_text("weights", encoding="utf-8")

    monkeypatch.setattr("edge_vision.pipeline.model_manager.urlretrieve", fake_urlretrieve)
    selected = manager.ensure_model()

    assert selected.exists()
    assert selected.read_text(encoding="utf-8") == "weights"
    assert calls == [("https://models.example/yolo/missing.pt", tmp_path / "missing.pt")]

