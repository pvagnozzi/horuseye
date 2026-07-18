# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Configuration schemas for the edge vision platform."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal


@dataclass(slots=True)
class AppSettings:
    mode: Literal["cli", "tli"] = "tli"
    poll_interval_seconds: float = 2.0
    log_level: str = "INFO"
    theme: str = "holo-vision"
    detailed_logs: bool = True


@dataclass(slots=True)
class TliSettings:
    theme: str = "holo-vision"
    enable_emoji: bool = True
    enable_ascii_art: bool = True
    enable_opencv_preview: bool = True
    show_help_footer: bool = True


@dataclass(slots=True)
class TelemetrySettings:
    enabled: bool = False
    service_name: str = "horuseye"
    service_version: str = "0.1.0"
    environment: str = "edge"
    otlp_endpoint: str = "http://localhost:4317"
    otlp_insecure: bool = True


@dataclass(slots=True)
class CameraSettings:
    sources: list[str] = field(default_factory=list)
    probe_max_usb_index: int = 5
    enable_picam: bool = True


@dataclass(slots=True)
class MotionSettings:
    enabled: bool = True
    threshold: int = 25
    min_area: int = 500
    cooldown_seconds: float = 1.0
    gaussian_blur_kernel: int = 5


@dataclass(slots=True)
class QueueSettings:
    backend: Literal["thread", "process", "remote"] = "thread"
    maxsize: int = 128


@dataclass(slots=True)
class YoloSettings:
    enabled: bool = True
    model_name: str = "yolo11n.pt"
    model_cache_dir: Path = field(default_factory=lambda: Path("models"))
    model_base_url: str = (
        "https://github.com/ultralytics/assets/releases/download/v8.3.0"
    )
    confidence: float = 0.25


@dataclass(slots=True)
class RemoteStorageSettings:
    enabled: bool = False
    backend: Literal["none", "samba", "gdrive", "onedrive", "amazon"] = "none"
    destination: str = ""
    api_base_url: str = ""
    token: str = ""


@dataclass(slots=True)
class StorageSettings:
    local_dir: Path = field(default_factory=lambda: Path("storage/local"))
    save_original: bool = True
    save_annotated: bool = True
    save_json: bool = True
    remote: RemoteStorageSettings = field(default_factory=RemoteStorageSettings)


@dataclass(slots=True)
class RootSettings:
    app: AppSettings = field(default_factory=AppSettings)
    tli: TliSettings = field(default_factory=TliSettings)
    telemetry: TelemetrySettings = field(default_factory=TelemetrySettings)
    camera: CameraSettings = field(default_factory=CameraSettings)
    motion: MotionSettings = field(default_factory=MotionSettings)
    queue: QueueSettings = field(default_factory=QueueSettings)
    yolo: YoloSettings = field(default_factory=YoloSettings)
    storage: StorageSettings = field(default_factory=StorageSettings)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> RootSettings:
        app = AppSettings(**payload.get("app", {}))
        tli_payload = payload.get("tli", {})
        if "theme" not in tli_payload and app.theme:
            tli_payload["theme"] = app.theme
        tli = TliSettings(**tli_payload)
        telemetry = TelemetrySettings(**payload.get("telemetry", {}))
        camera = CameraSettings(**payload.get("camera", {}))
        motion = MotionSettings(**payload.get("motion", {}))
        queue = QueueSettings(**payload.get("queue", {}))
        yolo_payload = payload.get("yolo", {})
        if "model_cache_dir" in yolo_payload:
            yolo_payload["model_cache_dir"] = Path(yolo_payload["model_cache_dir"])
        yolo = YoloSettings(**yolo_payload)
        storage_payload = payload.get("storage", {})
        if "local_dir" in storage_payload:
            storage_payload["local_dir"] = Path(storage_payload["local_dir"])
        remote = RemoteStorageSettings(**storage_payload.get("remote", {}))
        storage = StorageSettings(
            local_dir=storage_payload.get("local_dir", Path("storage/local")),
            save_original=storage_payload.get("save_original", True),
            save_annotated=storage_payload.get("save_annotated", True),
            save_json=storage_payload.get("save_json", True),
            remote=remote,
        )
        return cls(
            app=app,
            tli=tli,
            telemetry=telemetry,
            camera=camera,
            motion=motion,
            queue=queue,
            yolo=yolo,
            storage=storage,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "app": {
                "mode": self.app.mode,
                "poll_interval_seconds": self.app.poll_interval_seconds,
                "log_level": self.app.log_level,
                "theme": self.app.theme,
                "detailed_logs": self.app.detailed_logs,
            },
            "tli": {
                "theme": self.tli.theme,
                "enable_emoji": self.tli.enable_emoji,
                "enable_ascii_art": self.tli.enable_ascii_art,
                "enable_opencv_preview": self.tli.enable_opencv_preview,
                "show_help_footer": self.tli.show_help_footer,
            },
            "telemetry": {
                "enabled": self.telemetry.enabled,
                "service_name": self.telemetry.service_name,
                "service_version": self.telemetry.service_version,
                "environment": self.telemetry.environment,
                "otlp_endpoint": self.telemetry.otlp_endpoint,
                "otlp_insecure": self.telemetry.otlp_insecure,
            },
            "camera": {
                "sources": self.camera.sources,
                "probe_max_usb_index": self.camera.probe_max_usb_index,
                "enable_picam": self.camera.enable_picam,
            },
            "motion": {
                "enabled": self.motion.enabled,
                "threshold": self.motion.threshold,
                "min_area": self.motion.min_area,
                "cooldown_seconds": self.motion.cooldown_seconds,
                "gaussian_blur_kernel": self.motion.gaussian_blur_kernel,
            },
            "queue": {
                "backend": self.queue.backend,
                "maxsize": self.queue.maxsize,
            },
            "yolo": {
                "enabled": self.yolo.enabled,
                "model_name": self.yolo.model_name,
                "model_cache_dir": str(self.yolo.model_cache_dir),
                "model_base_url": self.yolo.model_base_url,
                "confidence": self.yolo.confidence,
            },
            "storage": {
                "local_dir": str(self.storage.local_dir),
                "save_original": self.storage.save_original,
                "save_annotated": self.storage.save_annotated,
                "save_json": self.storage.save_json,
                "remote": {
                    "enabled": self.storage.remote.enabled,
                    "backend": self.storage.remote.backend,
                    "destination": self.storage.remote.destination,
                    "api_base_url": self.storage.remote.api_base_url,
                    "token": self.storage.remote.token,
                },
            },
        }

    def apply_overrides(self, updates: dict[str, Any]) -> RootSettings:
        payload = self.to_dict()
        _merge_dict(payload, updates)
        return RootSettings.from_dict(payload)


def _merge_dict(base: dict[str, Any], updates: dict[str, Any]) -> None:
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge_dict(base[key], value)
        else:
            base[key] = value
