# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Motion detection service."""

from __future__ import annotations

from dataclasses import dataclass
from time import monotonic

import cv2
import numpy as np

from edge_vision.config.schema import MotionSettings
from edge_vision.types import FrameEvent, MotionEvent


@dataclass(slots=True)
class MotionDetector:
    """Configurable frame differencing based motion detector."""

    settings: MotionSettings
    _previous_gray: np.ndarray | None = None
    _last_detection_ts: float = 0.0

    def detect(self, frame_event: FrameEvent) -> MotionEvent | None:
        gray = cv2.cvtColor(frame_event.frame, cv2.COLOR_BGR2GRAY)
        kernel = self.settings.gaussian_blur_kernel
        if kernel % 2 == 0:
            kernel += 1
        gray = cv2.GaussianBlur(gray, (kernel, kernel), 0)

        if self._previous_gray is None:
            self._previous_gray = gray
            return None

        if self._previous_gray.shape != gray.shape:
            self._previous_gray = gray
            return None

        frame_delta = cv2.absdiff(self._previous_gray, gray)
        _, threshold = cv2.threshold(
            frame_delta,
            self.settings.threshold,
            255,
            cv2.THRESH_BINARY,
        )
        threshold = cv2.dilate(threshold, None, iterations=2)
        contours, _hierarchy = cv2.findContours(
            threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        self._previous_gray = gray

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
