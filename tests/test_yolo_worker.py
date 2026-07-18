# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for YOLO worker artifact generation."""

from pathlib import Path

import numpy as np

from edge_vision.config.schema import YoloSettings
from edge_vision.pipeline.model_manager import ModelManager
from edge_vision.pipeline.queue_transport import ThreadQueueTransport
from edge_vision.pipeline.yolo_worker import YoloWorker
from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.types import MotionEvent


class _Value:
    def __init__(self, value: float) -> None:
        self._value = value

    def item(self) -> float:
        return self._value


class _Vector:
    def __init__(self, values: list[float]) -> None:
        self._values = values

    def tolist(self) -> list[float]:
        return self._values


class _Box:
    def __init__(self) -> None:
        self.cls = [_Value(0)]
        self.conf = [_Value(0.91)]
        self.xyxy = [_Vector([10.0, 20.0, 30.0, 40.0])]


class _Result:
    names = {0: "bird"}
    boxes = [_Box()]

    def plot(self):
        return np.zeros((24, 24, 3), dtype=np.uint8)


class _FakeModel:
    def __call__(self, _frame, conf: float, verbose: bool):
        assert conf == 0.4
        assert verbose is False
        return [_Result()]


def test_extract_detections_from_result(tmp_path: Path) -> None:
    settings = YoloSettings(model_cache_dir=tmp_path)
    worker = YoloWorker(
        queue_transport=ThreadQueueTransport(maxsize=2),
        model_manager=ModelManager(settings),
        output_dir=tmp_path / "out",
        storage_adapter=LocalStorageAdapter(tmp_path / "storage"),
        confidence=0.4,
    )

    detections = worker._extract_detections(_Result())
    assert len(detections) == 1
    assert detections[0].label == "bird"
    assert detections[0].confidence == 0.91
    assert detections[0].bbox_xyxy == (10.0, 20.0, 30.0, 40.0)


def test_process_motion_event_creates_artifacts(tmp_path: Path) -> None:
    settings = YoloSettings(model_cache_dir=tmp_path)
    worker = YoloWorker(
        queue_transport=ThreadQueueTransport(maxsize=2),
        model_manager=ModelManager(settings),
        output_dir=tmp_path / "out",
        storage_adapter=LocalStorageAdapter(tmp_path / "storage"),
        confidence=0.4,
    )
    worker._model = _FakeModel()
    event = MotionEvent(
        source_id="cam-0",
        frame=np.zeros((24, 24, 3), dtype=np.uint8),
        timestamp_utc="2026-02-01T11:22:33+00:00",
    )

    artifact, annotated_frame = worker._process_motion_event(event)
    assert artifact.original_path is not None and artifact.original_path.exists()
    assert artifact.annotated_path is not None and artifact.annotated_path.exists()
    assert artifact.json_path is not None and artifact.json_path.exists()
    assert artifact.metadata["source_id"] == "cam-0"
    assert artifact.metadata["detections"][0]["label"] == "bird"
    assert event.frame.shape == annotated_frame.shape
