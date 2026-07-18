# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Polling worker thread that reads frames from configured camera sources."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable

import numpy as np

from edge_vision.camera.probe import CameraSource
from edge_vision.pipeline.queue_transport import QueueTransport
from edge_vision.types import FrameEvent
from edge_vision.utils.opencv_compat import cv2
from edge_vision.utils.telemetry import TelemetryManager


class PollingWorker(threading.Thread):
    """Background worker polling cameras and pushing frames to queue."""

    def __init__(
        self,
        sources: list[CameraSource],
        interval_seconds: float,
        frame_queue: QueueTransport[FrameEvent],
        frame_observer: Callable[[FrameEvent], None] | None = None,
        telemetry: TelemetryManager | None = None,
    ) -> None:
        super().__init__(name="polling-worker", daemon=True)
        self._sources = sources
        self._interval_seconds = interval_seconds
        self._frame_queue = frame_queue
        self._frame_observer = frame_observer
        self._telemetry = telemetry or TelemetryManager(enabled=False)
        self._stop_event = threading.Event()
        self._logger = logging.getLogger(self.__class__.__name__)

    def run(self) -> None:
        self._logger.info("Polling worker started with %d sources.", len(self._sources))
        while not self._stop_event.is_set():
            for source in self._sources:
                with self._telemetry.span(
                    "polling.read_frame",
                    attributes={"source.id": source.source_id, "source.type": source.source_type},
                ):
                    try:
                        frame = self._read_frame(source)
                    except (RuntimeError, ValueError):
                        self._logger.exception(
                            "Frame acquisition failed for source %s.",
                            source.source_id,
                        )
                        continue
                    if frame is None:
                        self._logger.warning(
                            "Skipping frame from source %s (invalid frame).",
                            source.source_id,
                        )
                        continue
                    event = FrameEvent(source_id=source.source_id, frame=frame)
                    self._frame_queue.put(event)
                    if self._frame_observer is not None:
                        self._frame_observer(event)
            time.sleep(self._interval_seconds)
        self._logger.info("Polling worker stopped.")

    def stop(self) -> None:
        self._stop_event.set()

    def _read_frame(self, source: CameraSource) -> np.ndarray | None:
        if not hasattr(cv2, "VideoCapture"):
            return None
        if source.source_type == "usb":
            capture = cv2.VideoCapture(int(source.source_ref))
            ok, frame = capture.read()
            capture.release()
            if ok and frame is not None and frame.size > 0:
                return frame
            return None
        if source.source_type == "picam":
            try:
                from picamera2 import Picamera2  # type: ignore[import-not-found]
            except ImportError as exc:
                raise RuntimeError(
                    "PiCam support requested but picamera2 is not installed."
                ) from exc
            camera = Picamera2()
            camera.configure(camera.create_preview_configuration())
            camera.start()
            frame = camera.capture_array()
            camera.stop()
            if frame is None or frame.size == 0:
                return None
            return frame
        return None
