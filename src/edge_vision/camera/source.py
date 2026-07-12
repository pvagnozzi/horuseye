# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""VideoSource abstractions for OpenCV (USB) and PiCamera backends."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from types import TracebackType
from typing import Protocol

import numpy as np

from edge_vision.camera.probe import CameraSource
from edge_vision.utils.opencv_compat import cv2

# ---------------------------------------------------------------------------
# Private protocols — pure static-analysis contracts, no runtime overhead
# ---------------------------------------------------------------------------


class _CaptureProto(Protocol):
    """Structural interface satisfied by cv2.VideoCapture and its fallback."""

    def read(self) -> tuple[bool, np.ndarray | None]: ...

    def release(self) -> None: ...


class _PiCam2Proto(Protocol):
    """Structural interface for picamera2.Picamera2."""

    def configure(self, config: object) -> None: ...

    def create_preview_configuration(self) -> object: ...

    def start(self) -> None: ...

    def stop(self) -> None: ...

    def capture_array(self) -> np.ndarray: ...


# ---------------------------------------------------------------------------
# Abstract base class
# ---------------------------------------------------------------------------


class VideoSource(ABC):
    """Abstract base class for all camera backends.

    Subclasses wrap a hardware or virtual camera and expose a uniform
    ``open / close / read_frame`` lifecycle.

    .. warning::
        VideoSource instances are **not** thread-safe.  Use them from a single
        thread (e.g. from :class:`VideoSourceMonitor`).

    Example::

        with OpenCVVideoSource(device_index=0) as source:
            frame = source.read_frame()
    """

    @property
    @abstractmethod
    def source_id(self) -> str:
        """Unique identifier for this source (e.g. ``"usb-0"``)."""

    @property
    @abstractmethod
    def source_type(self) -> str:
        """Backend tag, e.g. ``"usb"`` or ``"picam"``."""

    @property
    @abstractmethod
    def source_ref(self) -> str:
        """Implementation-specific reference string (device index, URI, …)."""

    @property
    @abstractmethod
    def is_open(self) -> bool:
        """``True`` when the underlying capture device is ready for reading."""

    @abstractmethod
    def open(self) -> None:
        """Open and initialise the capture device.

        Raises:
            RuntimeError: if the device cannot be opened.
        """

    @abstractmethod
    def close(self) -> None:
        """Release the capture device and free associated resources.

        Safe to call even when the device was never opened or is already closed.
        """

    @abstractmethod
    def read_frame(self) -> np.ndarray | None:
        """Capture and return one frame, or ``None`` on transient failure."""

    @property
    def camera_source(self) -> CameraSource:
        """Return a :class:`~edge_vision.camera.probe.CameraSource` descriptor.

        Enables VideoSource instances to be passed to pipeline components
        that expect the legacy :class:`CameraSource` dataclass.
        """
        return CameraSource(
            source_id=self.source_id,
            source_ref=self.source_ref,
            source_type=self.source_type,
        )

    # --- context-manager support ------------------------------------------

    def __enter__(self) -> VideoSource:
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool | None:
        self.close()
        return None


# ---------------------------------------------------------------------------
# Concrete implementations
# ---------------------------------------------------------------------------


class OpenCVVideoSource(VideoSource):
    """USB / V4L2 camera backend using :mod:`cv2.VideoCapture`.

    Unlike the legacy :class:`~edge_vision.pipeline.polling.PollingWorker`
    which re-opens the device on every frame, this class keeps the capture
    device open for the lifetime of the source, which is more efficient and
    allows the driver to maintain its internal buffers.

    Args:
        device_index: Integer device index passed to ``cv2.VideoCapture``.
        source_id: Optional custom identifier; defaults to ``"usb-{index}"``.
    """

    def __init__(self, device_index: int, source_id: str | None = None) -> None:
        self._device_index = device_index
        self._source_id = source_id or f"usb-{device_index}"
        self._capture: _CaptureProto | None = None
        self._logger = logging.getLogger(self.__class__.__name__)

    # --- VideoSource interface --------------------------------------------

    @property
    def source_id(self) -> str:
        return self._source_id

    @property
    def source_type(self) -> str:
        return "usb"

    @property
    def source_ref(self) -> str:
        return str(self._device_index)

    @property
    def is_open(self) -> bool:
        if self._capture is None:
            return False
        # isOpened() is present on real cv2.VideoCapture but absent from the
        # numpy-only fallback; guard with hasattr for testability.
        if hasattr(self._capture, "isOpened"):
            return bool(self._capture.isOpened())  # type: ignore[union-attr]
        return True  # fallback capture exists → treat as open

    def open(self) -> None:
        """Open the USB camera.

        Idempotent: a second call while already open is a no-op.

        Raises:
            RuntimeError: when real cv2 is available but the device index is invalid.
        """
        if self._capture is not None:
            return
        capture = cv2.VideoCapture(self._device_index)
        # Real cv2 exposes isOpened(); the numpy fallback does not.
        if hasattr(capture, "isOpened") and not capture.isOpened():
            if hasattr(capture, "release"):
                capture.release()
            raise RuntimeError(f"Cannot open USB camera at device index {self._device_index}.")
        self._capture = capture
        self._logger.info(
            "Opened USB camera %s (device index %d).", self._source_id, self._device_index
        )

    def close(self) -> None:
        if self._capture is None:
            return
        self._capture.release()
        self._capture = None
        self._logger.debug("Closed USB camera %s.", self._source_id)

    def read_frame(self) -> np.ndarray | None:
        if self._capture is None:
            return None
        ok, frame = self._capture.read()
        if ok and frame is not None and frame.size > 0:
            return frame
        return None


class PiCameraVideoSource(VideoSource):
    """Raspberry Pi camera backend using :mod:`picamera2`.

    The ``picamera2`` library is an optional runtime dependency; it must be
    installed on the target Raspberry Pi device.  Attempting to open this
    source on a non-Pi host will raise a :class:`RuntimeError`.

    Args:
        camera_index: Camera index passed to ``Picamera2``; defaults to ``0``.
        source_id: Optional custom identifier; defaults to ``"picam-{index}"``.
    """

    def __init__(self, camera_index: int = 0, source_id: str | None = None) -> None:
        self._camera_index = camera_index
        self._source_id = source_id or f"picam-{camera_index}"
        self._camera: _PiCam2Proto | None = None
        self._logger = logging.getLogger(self.__class__.__name__)

    # --- VideoSource interface --------------------------------------------

    @property
    def source_id(self) -> str:
        return self._source_id

    @property
    def source_type(self) -> str:
        return "picam"

    @property
    def source_ref(self) -> str:
        return f"picamera2://{self._camera_index}"

    @property
    def is_open(self) -> bool:
        return self._camera is not None

    def open(self) -> None:
        """Open the PiCamera.

        Idempotent: a second call while already open is a no-op.

        Raises:
            RuntimeError: when ``picamera2`` is not installed, or the camera
                index does not correspond to a real device.
        """
        if self._camera is not None:
            return
        try:
            from picamera2 import Picamera2  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "PiCamera support requested but 'picamera2' is not installed.  "
                "Install it on the target Raspberry Pi device."
            ) from exc
        camera: _PiCam2Proto = Picamera2(self._camera_index)
        camera.configure(camera.create_preview_configuration())
        camera.start()
        self._camera = camera
        self._logger.info("Opened PiCamera %s (index %d).", self._source_id, self._camera_index)

    def close(self) -> None:
        if self._camera is None:
            return
        try:
            self._camera.stop()
        except Exception:
            self._logger.warning(
                "Error while stopping PiCamera %s.", self._source_id, exc_info=True
            )
        self._camera = None
        self._logger.debug("Closed PiCamera %s.", self._source_id)

    def read_frame(self) -> np.ndarray | None:
        if self._camera is None:
            return None
        try:
            frame: np.ndarray = self._camera.capture_array()
            if frame.size > 0:
                return frame
        except Exception:
            self._logger.warning("Frame capture failed for %s.", self._source_id, exc_info=True)
        return None
