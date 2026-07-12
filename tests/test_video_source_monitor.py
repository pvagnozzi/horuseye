# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for VideoSourceMonitor."""

from __future__ import annotations

import threading

import numpy as np

from edge_vision.camera.monitor import VideoSourceMonitor
from edge_vision.camera.source import VideoSource
from edge_vision.config.schema import MotionSettings
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.types import MotionEvent

# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------

_DUMMY_FRAME = np.zeros((64, 64, 3), dtype=np.uint8)
_MOTION_FRAME = np.ones((64, 64, 3), dtype=np.uint8) * 200


class _StubVideoSource(VideoSource):
    """Minimal in-memory VideoSource for unit tests."""

    def __init__(self, frames: list[np.ndarray | None]) -> None:
        self._frames = iter(frames)
        self._open = False
        self.open_count = 0
        self.close_count = 0

    @property
    def source_id(self) -> str:
        return "stub-0"

    @property
    def source_type(self) -> str:
        return "stub"

    @property
    def source_ref(self) -> str:
        return "stub://0"

    @property
    def is_open(self) -> bool:
        return self._open

    def open(self) -> None:
        self._open = True
        self.open_count += 1

    def close(self) -> None:
        self._open = False
        self.close_count += 1

    def read_frame(self) -> np.ndarray | None:
        try:
            return next(self._frames)
        except StopIteration:
            return None


class _ErrorVideoSource(VideoSource):
    """VideoSource that always raises on read_frame."""

    @property
    def source_id(self) -> str:
        return "error-0"

    @property
    def source_type(self) -> str:
        return "stub"

    @property
    def source_ref(self) -> str:
        return "stub://error"

    @property
    def is_open(self) -> bool:
        return True

    def open(self) -> None:
        return None

    def close(self) -> None:
        return None

    def read_frame(self) -> np.ndarray | None:
        raise RuntimeError("camera exploded")


def _default_detector() -> MotionDetector:
    return MotionDetector(
        MotionSettings(threshold=10, min_area=10, cooldown_seconds=0.0, gaussian_blur_kernel=3)
    )


# ---------------------------------------------------------------------------
# Helper: run monitor for N frames then stop
# ---------------------------------------------------------------------------


def _run_until_frames_exhausted(
    monitor: VideoSourceMonitor,
    timeout: float = 2.0,
) -> None:
    """Start monitor and join within *timeout* seconds."""
    monitor.start()
    monitor.join(timeout=timeout)
    if monitor.is_alive():
        monitor.stop()
        monitor.join(timeout=1.0)


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------


class TestVideoSourceMonitorLifecycle:
    def test_start_opens_source(self) -> None:
        source = _StubVideoSource(frames=[])
        monitor = VideoSourceMonitor(source, _default_detector(), on_motion=lambda _: None)
        monitor.start()
        assert source.open_count == 1
        monitor.stop()
        monitor.join(timeout=1.0)

    def test_source_closed_after_stop_and_join(self) -> None:
        source = _StubVideoSource(frames=[None] * 5)
        monitor = VideoSourceMonitor(source, _default_detector(), on_motion=lambda _: None)
        monitor.start()
        monitor.stop()
        monitor.join(timeout=2.0)
        assert not source.is_open
        assert source.close_count == 1

    def test_thread_exits_when_stop_called(self) -> None:
        source = _StubVideoSource(frames=[_DUMMY_FRAME] * 100)
        monitor = VideoSourceMonitor(source, _default_detector(), on_motion=lambda _: None)
        monitor.start()
        monitor.stop()
        monitor.join(timeout=2.0)
        assert not monitor.is_alive()

    def test_thread_is_daemon(self) -> None:
        source = _StubVideoSource(frames=[])
        monitor = VideoSourceMonitor(source, _default_detector(), on_motion=lambda _: None)
        assert monitor.daemon

    def test_thread_name_includes_source_id(self) -> None:
        source = _StubVideoSource(frames=[])
        monitor = VideoSourceMonitor(source, _default_detector(), on_motion=lambda _: None)
        assert "stub-0" in monitor.name


# ---------------------------------------------------------------------------
# Motion detection callback
# ---------------------------------------------------------------------------


class TestVideoSourceMonitorCallback:
    def test_on_motion_called_when_motion_detected(self) -> None:
        """Callback must fire when a significant frame change is detected."""
        detected_events: list[MotionEvent] = []
        detector = _default_detector()

        # Prime background then deliver a frame with big white block
        baseline = np.zeros((64, 64, 3), dtype=np.uint8)
        motion_frame = baseline.copy()
        motion_frame[10:40, 10:40] = 200

        frames: list[np.ndarray | None] = [baseline, motion_frame, None]
        source = _StubVideoSource(frames=frames)

        done = threading.Event()

        def _on_motion(event: MotionEvent) -> None:
            detected_events.append(event)
            done.set()

        monitor = VideoSourceMonitor(
            source, detector, on_motion=_on_motion, poll_interval_seconds=0.0
        )
        monitor.start()
        done.wait(timeout=2.0)
        monitor.stop()
        monitor.join(timeout=2.0)

        assert len(detected_events) >= 1
        assert detected_events[0].source_id == "stub-0"

    def test_on_motion_not_called_for_static_scene(self) -> None:
        """Callback must NOT fire when all frames are identical."""
        detected_events: list[MotionEvent] = []
        detector = _default_detector()

        static_frame = np.zeros((64, 64, 3), dtype=np.uint8)
        frames: list[np.ndarray | None] = [static_frame] * 5 + [None]
        source = _StubVideoSource(frames=frames)

        monitor = VideoSourceMonitor(
            source, detector, on_motion=detected_events.append, poll_interval_seconds=0.0
        )
        _run_until_frames_exhausted(monitor)

        assert len(detected_events) == 0

    def test_callback_exception_does_not_crash_monitor(self) -> None:
        """An exception inside on_motion must not kill the monitor thread."""
        call_count = 0
        detector = _default_detector()

        baseline = np.zeros((64, 64, 3), dtype=np.uint8)
        motion = baseline.copy()
        motion[10:40, 10:40] = 200
        frames: list[np.ndarray | None] = [baseline, motion, None]
        source = _StubVideoSource(frames=frames)

        finished = threading.Event()

        def _bad_callback(event: MotionEvent) -> None:
            nonlocal call_count
            call_count += 1
            finished.set()
            raise RuntimeError("callback failure")

        monitor = VideoSourceMonitor(
            source, detector, on_motion=_bad_callback, poll_interval_seconds=0.0
        )
        monitor.start()
        finished.wait(timeout=2.0)
        monitor.stop()
        monitor.join(timeout=2.0)

        # Thread must have exited cleanly despite the callback error
        assert not monitor.is_alive()


# ---------------------------------------------------------------------------
# Error resilience
# ---------------------------------------------------------------------------


class TestVideoSourceMonitorErrorResilience:
    def test_read_frame_error_does_not_crash_monitor(self) -> None:
        """RuntimeError from read_frame must be caught; monitor must exit cleanly."""
        source = _ErrorVideoSource()
        monitor = VideoSourceMonitor(
            source, _default_detector(), on_motion=lambda _: None, poll_interval_seconds=0.0
        )
        monitor.start()
        # Let the monitor run briefly then stop it
        import time

        time.sleep(0.05)
        monitor.stop()
        monitor.join(timeout=2.0)
        assert not monitor.is_alive()
