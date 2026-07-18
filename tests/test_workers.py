# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for polling and motion workers."""

import queue
from dataclasses import dataclass

import numpy as np

from edge_vision.camera.probe import CameraSource
from edge_vision.config.schema import MotionSettings
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.pipeline.motion_worker import MotionWorker
from edge_vision.pipeline.polling import PollingWorker
from edge_vision.pipeline.queue_transport import ThreadQueueTransport
from edge_vision.types import FrameEvent


@dataclass
class _CaptureOk:
    index: int

    def read(self):
        return True, np.ones((4, 4, 3), dtype=np.uint8)

    def release(self) -> None:
        return None


def test_polling_worker_reads_usb_frame(monkeypatch) -> None:
    source = CameraSource(source_id="usb-0", source_ref="0", source_type="usb")
    queue_transport = ThreadQueueTransport[FrameEvent](maxsize=2)
    worker = PollingWorker(sources=[source], interval_seconds=0.0, frame_queue=queue_transport)

    monkeypatch.setattr("edge_vision.pipeline.polling.cv2.VideoCapture", _CaptureOk)
    frame = worker._read_frame(source)
    assert frame is not None
    assert frame.shape == (4, 4, 3)


def test_motion_worker_emits_motion_event() -> None:
    frame_queue = ThreadQueueTransport[FrameEvent](maxsize=4)
    motion_queue = ThreadQueueTransport(maxsize=4)
    detector = MotionDetector(
        settings=MotionSettings(
            threshold=10,
            min_area=1,
            cooldown_seconds=0.0,
            gaussian_blur_kernel=3,
        )
    )
    worker = MotionWorker(frame_queue=frame_queue, motion_queue=motion_queue, detector=detector)

    baseline = np.zeros((32, 32, 3), dtype=np.uint8)
    moved = baseline.copy()
    moved[5:20, 5:20] = 255
    frame_queue.put(FrameEvent(source_id="cam-0", frame=baseline))
    frame_queue.put(FrameEvent(source_id="cam-0", frame=moved))

    worker.start()
    motion = motion_queue.get(timeout_seconds=2.0)
    worker.stop()
    worker.join(timeout=1.0)

    assert motion.source_id == "cam-0"
    assert motion.frame.shape == (32, 32, 3)


def test_motion_worker_ignores_empty_queue() -> None:
    frame_queue = ThreadQueueTransport[FrameEvent](maxsize=1)
    motion_queue = ThreadQueueTransport(maxsize=1)
    detector = MotionDetector(
        settings=MotionSettings(
            threshold=10,
            min_area=1,
            cooldown_seconds=0.0,
            gaussian_blur_kernel=3,
        )
    )
    worker = MotionWorker(frame_queue=frame_queue, motion_queue=motion_queue, detector=detector)

    worker.start()
    worker.stop()
    worker.join(timeout=1.0)
    try:
        motion_queue.get(timeout_seconds=0.1)
    except queue.Empty:
        assert True
    else:
        raise AssertionError("Queue should be empty")
