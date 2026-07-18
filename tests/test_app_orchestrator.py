# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for application orchestrator wiring and factory methods."""

from pathlib import Path

from edge_vision.app import AppOrchestrator
from edge_vision.camera.probe import CameraSource
from edge_vision.config.manager import ConfigManager
from edge_vision.config.schema import RootSettings
from edge_vision.pipeline.queue_transport import (
    ProcessQueueTransport,
    RemoteQueueTransport,
    ThreadQueueTransport,
)
from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.storage.remote import GoogleDriveStorageAdapter


def _orchestrator(tmp_path: Path) -> AppOrchestrator:
    settings = RootSettings()
    manager = ConfigManager(tmp_path / "settings.toml")
    return AppOrchestrator(config_manager=manager, settings=settings)


def test_build_queue_transport_returns_expected_backend(tmp_path: Path) -> None:
    orchestrator = _orchestrator(tmp_path)
    thread_q = orchestrator._build_queue_transport("thread", 5)
    process_q = orchestrator._build_queue_transport("process", 5)
    remote_q = orchestrator._build_queue_transport("remote", 5)

    assert isinstance(thread_q, ThreadQueueTransport)
    assert isinstance(process_q, ProcessQueueTransport)
    assert isinstance(remote_q, RemoteQueueTransport)


def test_build_storage_adapter_returns_local_when_remote_disabled(tmp_path: Path) -> None:
    orchestrator = _orchestrator(tmp_path)
    storage = orchestrator._build_storage_adapter()
    assert isinstance(storage, LocalStorageAdapter)


def test_build_storage_adapter_returns_remote_backend(tmp_path: Path) -> None:
    orchestrator = _orchestrator(tmp_path)
    orchestrator._settings.storage.remote.enabled = True
    orchestrator._settings.storage.remote.backend = "gdrive"
    orchestrator._settings.storage.remote.destination = "https://remote/upload"
    storage = orchestrator._build_storage_adapter()

    assert isinstance(storage, GoogleDriveStorageAdapter)


def test_ensure_sources_uses_configured_sources_without_probe(tmp_path: Path) -> None:
    orchestrator = _orchestrator(tmp_path)
    orchestrator._settings.camera.sources = ["0", "1"]

    sources = orchestrator._ensure_sources()
    assert [source.source_id for source in sources] == ["cfg-0", "cfg-1"]


def test_ensure_sources_runs_probe_when_forced(monkeypatch, tmp_path: Path) -> None:
    settings = RootSettings()
    manager = ConfigManager(tmp_path / "settings.toml")
    orchestrator = AppOrchestrator(config_manager=manager, settings=settings, force_probe=True)

    def fake_probe(*_args, **_kwargs):
        return [CameraSource(source_id="usb-3", source_ref="3", source_type="usb")]

    monkeypatch.setattr("edge_vision.app.CameraProbeService.probe", fake_probe)
    sources = orchestrator._ensure_sources()

    assert len(sources) == 1
    assert sources[0].source_ref == "3"
    assert orchestrator._settings.camera.sources == ["3"]


def test_ensure_sources_returns_empty_list_when_probe_finds_none(
    monkeypatch,
    tmp_path: Path,
) -> None:
    orchestrator = _orchestrator(tmp_path)

    monkeypatch.setattr("edge_vision.app.CameraProbeService.probe", lambda *_args, **_kwargs: [])

    sources = orchestrator._ensure_sources()

    assert sources == []
