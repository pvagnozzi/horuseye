# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for camera probing service."""

import numpy as np

from edge_vision.camera.probe import CameraProbeService, CameraSource


class _FakeCapture:
    def __init__(self, index: int) -> None:
        self._index = index

    def read(self) -> tuple[bool, np.ndarray | None]:
        if self._index == 1:
            return True, np.ones((8, 8, 3), dtype=np.uint8)
        return False, None

    def release(self) -> None:
        return None


def test_probe_usb_filters_only_valid_sources(monkeypatch) -> None:
    monkeypatch.setattr("edge_vision.camera.probe.cv2.VideoCapture", _FakeCapture)
    service = CameraProbeService()

    sources = service._probe_usb(max_usb_index=2)
    assert [s.source_id for s in sources] == ["usb-1"]
    assert [s.source_ref for s in sources] == ["1"]


def test_probe_combines_usb_and_picam(monkeypatch) -> None:
    service = CameraProbeService()
    monkeypatch.setattr(service, "_probe_usb", lambda _max: [])
    monkeypatch.setattr(
        service,
        "_probe_picam",
        lambda: [
            CameraSource(
                source_id="picam-0",
                source_ref="picamera2://0",
                source_type="picam",
            )
        ],
    )

    sources = service.probe(max_usb_index=1, enable_picam=True)
    assert len(sources) == 1
    assert sources[0].source_id == "picam-0"
