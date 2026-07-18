# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for local and remote storage adapters."""

from pathlib import Path

from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.storage.remote import (
    GoogleDriveStorageAdapter,
    OneDriveStorageAdapter,
    SambaStorageAdapter,
    _upload_via_http_api,
)
from edge_vision.types import DetectionArtifact


def _create_artifact(tmp_path: Path, include_json: bool = True) -> DetectionArtifact:
    source_dir = tmp_path / "src"
    source_dir.mkdir(parents=True, exist_ok=True)
    original = source_dir / "o.jpg"
    annotated = source_dir / "a.jpg"
    original.write_bytes(b"original")
    annotated.write_bytes(b"annotated")
    json_path = source_dir / "m.json"
    if include_json:
        json_path.write_text('{"k":"v"}', encoding="utf-8")
    return DetectionArtifact(
        source_id="cam-1",
        timestamp_utc="2026-01-01T10:10:10+00:00",
        original_path=original,
        annotated_path=annotated,
        json_path=json_path if include_json else None,
        metadata={"k": "v"},
    )


def test_local_storage_copies_artifacts(tmp_path: Path) -> None:
    adapter = LocalStorageAdapter(tmp_path / "local")
    artifact = _create_artifact(tmp_path, include_json=True)

    adapter.store(artifact)
    target = adapter.root_dir() / "cam-1"
    assert (target / "o.jpg").read_bytes() == b"original"
    assert (target / "a.jpg").read_bytes() == b"annotated"
    assert (target / "m.json").read_text(encoding="utf-8") == '{"k":"v"}'


def test_local_storage_writes_json_fallback(tmp_path: Path) -> None:
    adapter = LocalStorageAdapter(tmp_path / "local")
    artifact = _create_artifact(tmp_path, include_json=False)

    adapter.store(artifact)
    target = adapter.root_dir() / "cam-1"
    fallback_name = "2026-01-01T10-10-10+00-00.json"
    assert (target / fallback_name).exists()


def test_samba_storage_copies_to_destination(tmp_path: Path) -> None:
    destination = tmp_path / "samba"
    adapter = SambaStorageAdapter(str(destination))
    artifact = _create_artifact(tmp_path)

    adapter.store(artifact)
    assert (destination / "cam-1" / "o.jpg").exists()
    assert (destination / "cam-1" / "a.jpg").exists()
    assert (destination / "cam-1" / "m.json").exists()


def test_cloud_adapter_uses_upload_helper(monkeypatch, tmp_path: Path) -> None:
    artifact = _create_artifact(tmp_path)
    calls: list[tuple[str, str, str]] = []

    def fake_upload(destination: str, provider: str, payload: DetectionArtifact) -> None:
        calls.append((destination, provider, payload.source_id))

    monkeypatch.setattr("edge_vision.storage.remote._upload_via_http_api", fake_upload)

    GoogleDriveStorageAdapter("https://example/upload").store(artifact)
    OneDriveStorageAdapter("https://example/upload").store(artifact)
    assert calls == [
        ("https://example/upload", "gdrive", "cam-1"),
        ("https://example/upload", "onedrive", "cam-1"),
    ]


def test_upload_raises_when_destination_is_missing(tmp_path: Path) -> None:
    artifact = _create_artifact(tmp_path)
    try:
        _upload_via_http_api("", "gdrive", artifact)
    except ValueError as exc:
        assert "destination endpoint is not configured" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

