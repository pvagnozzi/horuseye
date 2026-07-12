# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""VideoSourceMonitor: per-source motion detection with event callbacks."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable

import numpy as np

from edge_vision.camera.source import VideoSource
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.types import FrameEvent, MotionEvent


class VideoSourceMonitor(threading.Thread):
    """Monitors a single :class:`VideoSource` for motion and fires a callback.

    Each monitor owns one :class:`VideoSource` instance and one
    :class:`MotionDetector` instance.  Frames are polled at a configurable
    interval; when motion is detected the ``on_motion`` callable is invoked
    **synchronously from the monitor thread**.

    .. important::
        The ``on_motion`` callback runs inside the monitor thread.  It must be
        thread-safe and must not block for an extended period of time.

    Lifecycle::

        monitor = VideoSourceMonitor(source, detector, on_motion=handler)
        monitor.start()           # opens source, launches thread
        ...
        monitor.stop()            # signals thread to exit
        monitor.join(timeout=5)   # waits for thread + source close

    Args:
        source: Camera backend to poll.  The monitor takes ownership of the
            source lifecycle (open / close).
        detector: Motion detector to apply to each frame.
        on_motion: Callback invoked with the :class:`MotionEvent` when motion
            is detected.  Exceptions raised inside the callback are caught and
            logged so they never crash the monitor loop.
        poll_interval_seconds: Sleep duration between successive frame reads.
            Defaults to 0.1 s (10 fps).
    """

    def __init__(
        self,
        source: VideoSource,
        detector: MotionDetector,
        on_motion: Callable[[MotionEvent], None],
        poll_interval_seconds: float = 0.1,
    ) -> None:
        super().__init__(name=f"monitor-{source.source_id}", daemon=True)
        self._source = source
        self._detector = detector
        self._on_motion = on_motion
        self._poll_interval = poll_interval_seconds
        self._stop_event = threading.Event()
        self._logger = logging.getLogger(f"{self.__class__.__name__}[{source.source_id}]")

    # --- public API -------------------------------------------------------

    def start(self) -> None:
        """Open the video source then start the monitor thread.

        The source is opened here (before the thread is spawned) so that any
        :class:`RuntimeError` raised by the source surfaces synchronously in
        the calling thread rather than being silently swallowed inside the
        daemon thread.

        Raises:
            RuntimeError: forwarded from :meth:`VideoSource.open` if the
                camera cannot be opened.
        """
        self._source.open()
        super().start()
        self._logger.info(
            "Monitor started for source %s (interval=%.3fs).",
            self._source.source_id,
            self._poll_interval,
        )

    def stop(self) -> None:
        """Signal the monitor thread to stop.

        Non-blocking.  Call :meth:`threading.Thread.join` afterwards to wait
        for the thread — and the underlying source — to be fully closed.
        """
        self._stop_event.set()
        self._logger.debug("Stop requested for monitor %s.", self._source.source_id)

    # --- thread body -------------------------------------------------------

    def run(self) -> None:
        """Main loop: read → detect → fire callback; repeat until stopped."""
        self._logger.info("Monitor loop running for source %s.", self._source.source_id)
        try:
            while not self._stop_event.is_set():
                frame = self._read_frame_safe()
                if frame is not None:
                    motion_event = self._detect_safe(frame)
                    if motion_event is not None:
                        self._fire_safe(motion_event)
                time.sleep(self._poll_interval)
        finally:
            self._source.close()
            self._logger.info("Monitor loop exited for source %s.", self._source.source_id)

    # --- internal helpers --------------------------------------------------

    def _read_frame_safe(self) -> np.ndarray | None:
        try:
            return self._source.read_frame()
        except Exception:
            self._logger.exception("Error reading frame from source %s.", self._source.source_id)
            return None

    def _detect_safe(self, frame: np.ndarray) -> MotionEvent | None:
        frame_event = FrameEvent(source_id=self._source.source_id, frame=frame)
        try:
            return self._detector.detect(frame_event)
        except Exception:
            self._logger.exception("Motion detection error for source %s.", self._source.source_id)
            return None

    def _fire_safe(self, event: MotionEvent) -> None:
        try:
            self._on_motion(event)
        except Exception:
            self._logger.exception(
                "on_motion callback raised for source %s.", self._source.source_id
            )
