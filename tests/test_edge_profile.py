# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Edge-profile tests for constrained runtime settings."""

import numpy as np

from edge_vision.config.schema import MotionSettings, QueueSettings
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.pipeline.queue_transport import ThreadQueueTransport
from edge_vision.types import FrameEvent


def test_low_resource_profile_with_small_queue_and_low_resolution_frames() -> None:
    queue_settings = QueueSettings(backend="thread", maxsize=1)
    frame_queue = ThreadQueueTransport[FrameEvent](maxsize=queue_settings.maxsize)
    detector = MotionDetector(
        MotionSettings(
            threshold=5,
            min_area=4,
            cooldown_seconds=0.0,
            gaussian_blur_kernel=3,
        )
    )

    base = np.zeros((16, 16, 3), dtype=np.uint8)
    moved = base.copy()
    moved[2:8, 2:8] = 255

    frame_queue.put(FrameEvent(source_id="edge-cam", frame=base))
    first = detector.detect(frame_queue.get(timeout_seconds=1.0))
    frame_queue.put(FrameEvent(source_id="edge-cam", frame=moved))
    second = detector.detect(frame_queue.get(timeout_seconds=1.0))

    assert first is None
    assert second is not None

