# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Camera probing utilities for USB and PiCam sources."""

from __future__ import annotations

from dataclasses import dataclass

from edge_vision.utils.opencv_compat import cv2


@dataclass(slots=True)
class CameraSource:
    """Represents one active camera source."""

    source_id: str
    source_ref: str
    source_type: str


class CameraProbeService:
    """Probe and return active camera sources only."""

    def probe(self, max_usb_index: int, enable_picam: bool) -> list[CameraSource]:
        active_sources: list[CameraSource] = []
        active_sources.extend(self._probe_usb(max_usb_index))
        if enable_picam:
            active_sources.extend(self._probe_picam())
        return active_sources

    @staticmethod
    def _probe_usb(max_usb_index: int) -> list[CameraSource]:
        if not hasattr(cv2, "VideoCapture"):
            return []
        found: list[CameraSource] = []
        for index in range(max_usb_index + 1):
            capture = cv2.VideoCapture(index)
            ok, frame = capture.read()
            capture.release()
            if ok and frame is not None and frame.size > 0:
                found.append(
                    CameraSource(
                        source_id=f"usb-{index}",
                        source_ref=str(index),
                        source_type="usb",
                    )
                )
        return found

    def _probe_picam(self) -> list[CameraSource]:
        # Pi camera probing is lazy and optional by dependency.
        try:
            from picamera2 import Picamera2  # type: ignore[import-not-found]
        except ImportError:
            return []

        camera = Picamera2()
        camera.configure(camera.create_still_configuration())
        camera.start()
        frame = camera.capture_array()
        camera.stop()
        if frame is not None and frame.size > 0:
            return [
                CameraSource(
                    source_id="picam-0",
                    source_ref="picamera2://0",
                    source_type="picam",
                )
            ]
        return []
