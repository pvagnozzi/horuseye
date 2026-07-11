# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Motion detection service."""

from __future__ import annotations

from dataclasses import dataclass
from time import monotonic

from edge_vision.config.schema import MotionSettings
from edge_vision.types import FrameEvent, MotionEvent
from edge_vision.utils.opencv_compat import cv2


@dataclass(slots=True)
class MotionDetector:
    """Configurable background subtraction based motion detector."""

    settings: MotionSettings
    _background_subtractor: object | None = None
    _frame_shape: tuple[int, int] | None = None
    _last_detection_ts: float = 0.0

    def detect(self, frame_event: FrameEvent) -> MotionEvent | None:
        if not hasattr(cv2, "cvtColor") or not hasattr(cv2, "createBackgroundSubtractorMOG2"):
            return None
        gray = cv2.cvtColor(frame_event.frame, cv2.COLOR_BGR2GRAY)
        kernel = self.settings.gaussian_blur_kernel
        if kernel % 2 == 0:
            kernel += 1
        gray = cv2.GaussianBlur(gray, (kernel, kernel), 0)

        current_shape = gray.shape[:2]
        if self._background_subtractor is None or self._frame_shape != current_shape:
            self._background_subtractor = cv2.createBackgroundSubtractorMOG2(
                history=100,
                varThreshold=max(self.settings.threshold, 16),
                detectShadows=False,
            )
            self._frame_shape = current_shape
            self._background_subtractor.apply(gray, 1.0)
            return None

        threshold = self._background_subtractor.apply(gray, 0.0)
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
        if (now - self._last_detection_ts) < self.settings.cooldown_seconds:
            return None

        self._last_detection_ts = now
        return MotionEvent(source_id=frame_event.source_id, frame=frame_event.frame)
