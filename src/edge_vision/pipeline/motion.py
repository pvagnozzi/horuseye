# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Motion detection service."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import monotonic

from edge_vision.config.schema import MotionSettings
from edge_vision.types import FrameEvent, MotionEvent
from edge_vision.utils.opencv_compat import cv2


@dataclass(slots=True)
class MotionDetector:
    """Configurable background subtraction based motion detector."""

    settings: MotionSettings
    _background_subtractors: dict[str, object] = field(default_factory=dict)
    _frame_shapes: dict[str, tuple[int, int]] = field(default_factory=dict)
    _last_detection_ts: dict[str, float] = field(default_factory=dict)

    def detect(self, frame_event: FrameEvent) -> MotionEvent | None:
        if not hasattr(cv2, "cvtColor") or not hasattr(cv2, "createBackgroundSubtractorMOG2"):
            return None
        gray = cv2.cvtColor(frame_event.frame, cv2.COLOR_BGR2GRAY)
        kernel = self.settings.gaussian_blur_kernel
        if kernel % 2 == 0:
            kernel += 1
        gray = cv2.GaussianBlur(gray, (kernel, kernel), 0)

        source_id = frame_event.source_id
        current_shape = gray.shape[:2]
        subtractor = self._background_subtractors.get(source_id)
        source_shape = self._frame_shapes.get(source_id)
        if subtractor is None or source_shape != current_shape:
            subtractor = cv2.createBackgroundSubtractorMOG2(
                history=100,
                varThreshold=max(self.settings.threshold, 16),
                detectShadows=False,
            )
            self._background_subtractors[source_id] = subtractor
            self._frame_shapes[source_id] = current_shape
            subtractor.apply(gray, 1.0)
            return None

        threshold = subtractor.apply(gray, 0.0)
        _, threshold = cv2.threshold(threshold, 200, 255, cv2.THRESH_BINARY)
        threshold = cv2.dilate(threshold, None, iterations=2)
        contours, _hierarchy = cv2.findContours(
            threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            return None

        largest_area = max(cv2.contourArea(contour) for contour in contours)
        if largest_area < self.settings.min_area:
            return None

        now = monotonic()
        last_detection = self._last_detection_ts.get(source_id, 0.0)
        if (now - last_detection) < self.settings.cooldown_seconds:
            return None

        self._last_detection_ts[source_id] = now
        return MotionEvent(source_id=source_id, frame=frame_event.frame)
