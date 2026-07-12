# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for VideoSource implementations: OpenCVVideoSource and PiCameraVideoSource."""

from __future__ import annotations

import sys
import types as _types_mod
from dataclasses import dataclass
from unittest.mock import MagicMock

import numpy as np
import pytest

from edge_vision.camera.source import OpenCVVideoSource, PiCameraVideoSource, VideoSource

# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------

_DUMMY_FRAME = np.zeros((64, 64, 3), dtype=np.uint8)


@dataclass
class _FakeCapture:
    """Mimics a cv2.VideoCapture that opens successfully and returns a frame."""

    _frame: np.ndarray
    _opened: bool = True

    def isOpened(self) -> bool:  # noqa: N802
        return self._opened

    def read(self) -> tuple[bool, np.ndarray | None]:
        if not self._opened:
            return False, None
        return True, self._frame

    def release(self) -> None:
        self._opened = False


@dataclass
class _FailReadCapture:
    """Capture that opens fine but always fails to read a frame."""

    def isOpened(self) -> bool:  # noqa: N802
        return True

    def read(self) -> tuple[bool, np.ndarray | None]:
        return False, None

    def release(self) -> None:
        return None


@dataclass
class _FailCapture:
    """Mimics a cv2.VideoCapture whose device cannot be opened."""

    def isOpened(self) -> bool:  # noqa: N802
        return False

    def read(self) -> tuple[bool, np.ndarray | None]:
        return False, None

    def release(self) -> None:
        return None


@dataclass
class _NoIsOpenedCapture:
    """Mimics the numpy fallback VideoCapture that lacks isOpened()."""

    def read(self) -> tuple[bool, np.ndarray | None]:
        return False, None

    def release(self) -> None:
        return None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_fake_picamera2_module(mock_cam: MagicMock) -> _types_mod.ModuleType:
    """Return a fake picamera2 module whose Picamera2 class yields *mock_cam*."""
    fake = _types_mod.ModuleType("picamera2")
    fake.Picamera2 = MagicMock(return_value=mock_cam)  # type: ignore[attr-defined]
    return fake


# ---------------------------------------------------------------------------
# VideoSource ABC contract (tested via OpenCVVideoSource)
# ---------------------------------------------------------------------------


class TestVideoSourceInterface:
    def test_is_subclass_of_video_source(self) -> None:
        src = OpenCVVideoSource(device_index=0)
        assert isinstance(src, VideoSource)

    def test_camera_source_descriptor(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(device_index=2, source_id="cam-test")
        src.open()
        desc = src.camera_source
        assert desc.source_id == "cam-test"
        assert desc.source_type == "usb"
        assert desc.source_ref == "2"

    def test_context_manager_opens_and_closes(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(device_index=0)
        with src:
            assert src.is_open
        assert not src.is_open

    def test_context_manager_closes_on_exception(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(device_index=0)
        with pytest.raises(ValueError), src:
            raise ValueError("boom")
        assert not src.is_open


# ---------------------------------------------------------------------------
# OpenCVVideoSource
# ---------------------------------------------------------------------------


class TestOpenCVVideoSource:
    def test_default_source_id(self) -> None:
        assert OpenCVVideoSource(device_index=3).source_id == "usb-3"

    def test_custom_source_id(self) -> None:
        assert OpenCVVideoSource(0, source_id="front-cam").source_id == "front-cam"

    def test_source_type_is_usb(self) -> None:
        assert OpenCVVideoSource(0).source_type == "usb"

    def test_source_ref_is_device_index_string(self) -> None:
        assert OpenCVVideoSource(5).source_ref == "5"

    def test_is_open_false_before_open(self) -> None:
        assert not OpenCVVideoSource(0).is_open

    def test_open_sets_is_open(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(0)
        src.open()
        assert src.is_open

    def test_open_is_idempotent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        call_count = 0

        def _make_capture(idx: int) -> _FakeCapture:
            nonlocal call_count
            call_count += 1
            return _FakeCapture(_frame=_DUMMY_FRAME)

        monkeypatch.setattr("edge_vision.camera.source.cv2.VideoCapture", _make_capture)
        src = OpenCVVideoSource(0)
        src.open()
        src.open()
        assert call_count == 1

    def test_open_raises_for_invalid_device(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FailCapture(),
        )
        src = OpenCVVideoSource(99)
        with pytest.raises(RuntimeError, match="Cannot open USB camera at device index 99"):
            src.open()

    def test_open_without_is_opened_does_not_raise(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Fallback capture (no isOpened) must not raise; is_open must be True."""
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _NoIsOpenedCapture(),
        )
        src = OpenCVVideoSource(0)
        src.open()
        assert src.is_open

    def test_close_sets_is_open_false(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(0)
        src.open()
        src.close()
        assert not src.is_open

    def test_close_is_safe_when_not_open(self) -> None:
        OpenCVVideoSource(0).close()  # must not raise

    def test_read_frame_returns_frame_when_open(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FakeCapture(_frame=_DUMMY_FRAME),
        )
        src = OpenCVVideoSource(0)
        src.open()
        frame = src.read_frame()
        assert frame is not None
        assert frame.shape[0] == 64
        assert frame.shape[1] == 64

    def test_read_frame_returns_none_when_not_open(self) -> None:
        assert OpenCVVideoSource(0).read_frame() is None

    def test_read_frame_returns_none_on_bad_read(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            "edge_vision.camera.source.cv2.VideoCapture",
            lambda idx: _FailReadCapture(),
        )
        src = OpenCVVideoSource(0)
        src.open()
        assert src.read_frame() is None


# ---------------------------------------------------------------------------
# PiCameraVideoSource
# ---------------------------------------------------------------------------


class TestPiCameraVideoSource:
    def test_default_source_id(self) -> None:
        assert PiCameraVideoSource().source_id == "picam-0"

    def test_custom_source_id(self) -> None:
        assert PiCameraVideoSource(camera_index=1, source_id="rear-cam").source_id == "rear-cam"

    def test_source_type_is_picam(self) -> None:
        assert PiCameraVideoSource().source_type == "picam"

    def test_source_ref_includes_index(self) -> None:
        assert PiCameraVideoSource(camera_index=0).source_ref == "picamera2://0"

    def test_is_open_false_before_open(self) -> None:
        assert not PiCameraVideoSource().is_open

    def test_open_raises_when_picamera2_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """ImportError from picamera2 must surface as RuntimeError."""
        monkeypatch.setitem(sys.modules, "picamera2", None)  # type: ignore[misc]
        src = PiCameraVideoSource()
        with pytest.raises(RuntimeError, match="picamera2"):
            src.open()

    def test_open_configures_and_starts_camera(self, monkeypatch: pytest.MonkeyPatch) -> None:
        mock_cam = MagicMock()
        mock_cam.capture_array.return_value = _DUMMY_FRAME
        monkeypatch.setitem(sys.modules, "picamera2", _make_fake_picamera2_module(mock_cam))
        src = PiCameraVideoSource(camera_index=0)
        src.open()
        assert src.is_open
        mock_cam.configure.assert_called_once()
        mock_cam.start.assert_called_once()

    def test_is_open_false_after_close(self, monkeypatch: pytest.MonkeyPatch) -> None:
        mock_cam = MagicMock()
        mock_cam.capture_array.return_value = _DUMMY_FRAME
        monkeypatch.setitem(sys.modules, "picamera2", _make_fake_picamera2_module(mock_cam))
        src = PiCameraVideoSource()
        src.open()
        src.close()
        assert not src.is_open
        mock_cam.stop.assert_called_once()

    def test_read_frame_returns_frame(self, monkeypatch: pytest.MonkeyPatch) -> None:
        mock_cam = MagicMock()
        mock_cam.capture_array.return_value = _DUMMY_FRAME
        monkeypatch.setitem(sys.modules, "picamera2", _make_fake_picamera2_module(mock_cam))
        src = PiCameraVideoSource()
        src.open()
        frame = src.read_frame()
        assert frame is not None

    def test_read_frame_returns_none_when_not_open(self) -> None:
        assert PiCameraVideoSource().read_frame() is None

    def test_read_frame_returns_none_on_capture_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        mock_cam = MagicMock()
        mock_cam.capture_array.side_effect = RuntimeError("camera error")
        monkeypatch.setitem(sys.modules, "picamera2", _make_fake_picamera2_module(mock_cam))
        src = PiCameraVideoSource()
        src.open()
        assert src.read_frame() is None

    def test_close_safe_when_not_open(self) -> None:
        PiCameraVideoSource().close()  # must not raise

    def test_open_is_idempotent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        mock_cam = MagicMock()
        mock_cam.capture_array.return_value = _DUMMY_FRAME
        fake_module = _make_fake_picamera2_module(mock_cam)
        monkeypatch.setitem(sys.modules, "picamera2", fake_module)
        src = PiCameraVideoSource()
        src.open()
        src.open()
        # Picamera2 constructor called only once
        fake_module.Picamera2.assert_called_once()  # type: ignore[attr-defined]
