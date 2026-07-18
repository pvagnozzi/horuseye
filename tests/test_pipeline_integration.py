# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Integration test for motion -> YOLO -> storage pipeline."""

from pathlib import Path

import numpy as np

from edge_vision.camera.probe import CameraSource
from edge_vision.config.schema import MotionSettings, YoloSettings
from edge_vision.pipeline.model_manager import ModelManager
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.pipeline.queue_transport import ThreadQueueTransport
from edge_vision.pipeline.yolo_worker import YoloWorker
from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.types import FrameEvent


class _ModelValue:
    def __init__(self, value: float) -> None:
        self._value = value

    def item(self) -> float:
        return self._value


class _ModelVector:
    def __init__(self, values: list[float]) -> None:
        self._values = values

    def tolist(self) -> list[float]:
        return self._values


class _IntegrationBox:
    def __init__(self) -> None:
        self.cls = [_ModelValue(0)]
        self.conf = [_ModelValue(0.8)]
        self.xyxy = [_ModelVector([1.0, 2.0, 10.0, 12.0])]


class _IntegrationResult:
    names = {0: "bird"}
    boxes = [_IntegrationBox()]

    def plot(self):
        return np.full((32, 32, 3), 100, dtype=np.uint8)


class _IntegrationModel:
    def __call__(self, _frame, conf: float, verbose: bool):
        assert conf == 0.3
        assert verbose is False
        return [_IntegrationResult()]


def test_pipeline_motion_to_yolo_to_local_storage(tmp_path: Path) -> None:
    source = CameraSource(source_id="usb-0", source_ref="0", source_type="usb")
    _ = source  # Ensures probe source contract is part of integration context.

    detector = MotionDetector(
        MotionSettings(threshold=10, min_area=20, cooldown_seconds=0.0, gaussian_blur_kernel=3)
    )

    base = np.zeros((32, 32, 3), dtype=np.uint8)
    moved = base.copy()
    moved[4:20, 4:20] = 255

    first = detector.detect(FrameEvent(source_id="usb-0", frame=base))
    second = detector.detect(FrameEvent(source_id="usb-0", frame=moved))
    assert first is None
    assert second is not None

    yolo = YoloWorker(
        queue_transport=ThreadQueueTransport(maxsize=4),
        model_manager=ModelManager(YoloSettings(model_cache_dir=tmp_path / "models")),
        output_dir=tmp_path / "processed",
        storage_adapter=LocalStorageAdapter(tmp_path / "local"),
        confidence=0.3,
    )
    yolo._model = _IntegrationModel()
    artifact, annotated_frame = yolo._process_motion_event(second)
    yolo._storage_adapter.store(artifact)

    target = tmp_path / "local" / "usb-0"
    assert any(path.name.endswith("_original.jpg") for path in target.iterdir())
    assert any(path.name.endswith("_yolo.jpg") for path in target.iterdir())
    assert any(path.suffix == ".json" for path in target.iterdir())
    assert second.frame.shape == annotated_frame.shape
