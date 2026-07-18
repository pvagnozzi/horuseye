# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Motion processing worker bridging frame queue to motion queue."""

from __future__ import annotations

import logging
import queue
import threading

from edge_vision.pipeline.motion import MotionDetector
from edge_vision.pipeline.queue_transport import QueueTransport
from edge_vision.types import FrameEvent, MotionEvent
from edge_vision.utils.telemetry import TelemetryManager


class MotionWorker(threading.Thread):
    """Consumes frames, applies motion detection, emits motion events."""

    def __init__(
        self,
        frame_queue: QueueTransport[FrameEvent],
        motion_queue: QueueTransport[MotionEvent],
        detector: MotionDetector,
        telemetry: TelemetryManager | None = None,
    ) -> None:
        super().__init__(name="motion-worker", daemon=True)
        self._frame_queue = frame_queue
        self._motion_queue = motion_queue
        self._detector = detector
        self._telemetry = telemetry or TelemetryManager(enabled=False)
        self._stop_event = threading.Event()
        self._logger = logging.getLogger(self.__class__.__name__)

    def run(self) -> None:
        self._logger.info("Motion worker started.")
        while not self._stop_event.is_set():
            try:
                frame_event = self._frame_queue.get(timeout_seconds=1.0)
            except queue.Empty:
                continue
            try:
                with self._telemetry.span(
                    "motion.detect",
                    attributes={"source.id": frame_event.source_id},
                ):
                    motion_event = self._detector.detect(frame_event)
            except (RuntimeError, ValueError):
                self._logger.exception(
                    "Motion detection failed for source %s.",
                    frame_event.source_id,
                )
                continue
            if motion_event is not None:
                self._motion_queue.put(motion_event)
        self._logger.info("Motion worker stopped.")

    def stop(self) -> None:
        self._stop_event.set()
