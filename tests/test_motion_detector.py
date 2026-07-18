# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for motion detection behavior."""

import numpy as np

from edge_vision.config.schema import MotionSettings
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.types import FrameEvent


def test_motion_detector_detects_frame_difference() -> None:
    settings = MotionSettings(
        threshold=10,
        min_area=10,
        cooldown_seconds=0.0,
        gaussian_blur_kernel=3,
    )
    detector = MotionDetector(settings)

    baseline = np.zeros((64, 64, 3), dtype=np.uint8)
    moved = baseline.copy()
    moved[10:30, 10:30] = 255

    assert detector.detect(FrameEvent(source_id="cam-0", frame=baseline)) is None
    motion_event = detector.detect(FrameEvent(source_id="cam-0", frame=moved))
    assert motion_event is not None


def test_motion_detector_handles_frame_size_change() -> None:
    settings = MotionSettings(
        threshold=10,
        min_area=10,
        cooldown_seconds=0.0,
        gaussian_blur_kernel=3,
    )
    detector = MotionDetector(settings)

    first = np.zeros((64, 64, 3), dtype=np.uint8)
    resized = np.zeros((32, 32, 3), dtype=np.uint8)
    assert detector.detect(FrameEvent(source_id="cam-0", frame=first)) is None
    assert detector.detect(FrameEvent(source_id="cam-0", frame=resized)) is None


def test_motion_detector_keeps_independent_state_per_camera() -> None:
    settings = MotionSettings(
        threshold=10,
        min_area=10,
        cooldown_seconds=0.0,
        gaussian_blur_kernel=3,
    )
    detector = MotionDetector(settings)

    base_a = np.zeros((64, 64, 3), dtype=np.uint8)
    moved_a = base_a.copy()
    moved_a[8:28, 8:28] = 255

    base_b = np.zeros((64, 64, 3), dtype=np.uint8)
    moved_b = base_b.copy()
    moved_b[16:36, 16:36] = 255

    assert detector.detect(FrameEvent(source_id="cam-a", frame=base_a)) is None
    assert detector.detect(FrameEvent(source_id="cam-b", frame=base_b)) is None
    assert detector.detect(FrameEvent(source_id="cam-a", frame=moved_a)) is not None
    assert detector.detect(FrameEvent(source_id="cam-b", frame=moved_b)) is not None
