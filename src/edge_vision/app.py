# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Application orchestration for edge vision runtime."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np

from edge_vision.camera.probe import CameraProbeService, CameraSource
from edge_vision.config.manager import ConfigManager
from edge_vision.config.schema import RootSettings
from edge_vision.pipeline.model_manager import ModelManager
from edge_vision.pipeline.motion import MotionDetector
from edge_vision.pipeline.motion_worker import MotionWorker
from edge_vision.pipeline.polling import PollingWorker
from edge_vision.pipeline.queue_transport import (
    ProcessQueueTransport,
    QueueTransport,
    RemoteQueueTransport,
    ThreadQueueTransport,
)
from edge_vision.pipeline.yolo_worker import YoloWorker
from edge_vision.storage.base import StorageAdapter
from edge_vision.storage.local import LocalStorageAdapter
from edge_vision.storage.remote import (
    AmazonDriveStorageAdapter,
    GoogleDriveStorageAdapter,
    OneDriveStorageAdapter,
    RemoteStorageAdapter,
    SambaStorageAdapter,
)
from edge_vision.tli import TliController, TliLogHandler, TliStatus
from edge_vision.types import DetectionArtifact, FrameEvent, MotionEvent
from edge_vision.utils.logging_utils import configure_logging
from edge_vision.utils.telemetry import TelemetryManager, configure_telemetry


class AppOrchestrator:
    """Main service orchestrator."""

    def __init__(
        self,
        config_manager: ConfigManager,
        settings: RootSettings,
        force_probe: bool = False,
    ) -> None:
        self._config_manager = config_manager
        self._settings = settings
        self._force_probe = force_probe
        configure_logging(
            settings.app.log_level,
            detailed=settings.app.detailed_logs,
            service_name=settings.telemetry.service_name,
        )
        self._logger = logging.getLogger(self.__class__.__name__)
        self._telemetry: TelemetryManager = configure_telemetry(settings.telemetry)

    def run(self) -> None:
        workers: list[PollingWorker | MotionWorker | YoloWorker] = []
        tli_log_handler: TliLogHandler | None = None
        tli_controller: TliController | None = None
        with self._telemetry.span("app.run", attributes={"mode": self._settings.app.mode}):
            try:
                sources = self._ensure_sources()
                if self._settings.app.mode == "tli":
                    tli_controller = TliController(
                        self._settings.tli.theme,
                        enable_emoji=self._settings.tli.enable_emoji,
                        enable_ascii_art=self._settings.tli.enable_ascii_art,
                        enable_opencv_preview=self._settings.tli.enable_opencv_preview,
                        show_help_footer=self._settings.tli.show_help_footer,
                    )
                    tli_log_handler = self._attach_tli_log_handler(tli_controller)
                frame_queue = self._build_queue_transport(
                    self._settings.queue.backend,
                    self._settings.queue.maxsize,
                )
                motion_queue = self._build_queue_transport(
                    self._settings.queue.backend,
                    self._settings.queue.maxsize,
                )
                storage = self._build_storage_adapter()

                polling_worker = PollingWorker(
                    sources=sources,
                    interval_seconds=self._settings.app.poll_interval_seconds,
                    frame_queue=frame_queue,
                    frame_observer=(
                        self._make_tli_frame_observer(tli_controller)
                        if tli_controller is not None
                        else None
                    ),
                    telemetry=self._telemetry,
                )
                motion_worker = MotionWorker(
                    frame_queue=frame_queue,
                    motion_queue=motion_queue,
                    detector=MotionDetector(self._settings.motion),
                    telemetry=self._telemetry,
                )
                workers = [polling_worker, motion_worker]
                yolo_worker: YoloWorker | None = None
                if self._settings.yolo.enabled:
                    yolo_worker = YoloWorker(
                        queue_transport=motion_queue,
                        model_manager=ModelManager(self._settings.yolo),
                        output_dir=Path("storage/processed"),
                        storage_adapter=storage,
                        confidence=self._settings.yolo.confidence,
                        model_name=self._settings.yolo.model_name,
                        artifact_observer=(
                            self._make_tli_artifact_observer(tli_controller)
                            if tli_controller is not None
                            else None
                        ),
                        telemetry=self._telemetry,
                    )
                    workers.append(yolo_worker)

                for worker in workers:
                    worker.start()

                if self._settings.app.mode == "tli":
                    if tli_controller is None:
                        raise RuntimeError("TLI mode requested but controller is unavailable.")
                    self._run_tli(controller=tli_controller, sources=sources, storage=storage)
                    return
                self._run_cli_loop()
            except KeyboardInterrupt:
                self._logger.info("Shutdown requested by user.")
            except (RuntimeError, ValueError, OSError):
                self._logger.exception("Application stopped due to a runtime error.")
                raise
            finally:
                if tli_log_handler is not None:
                    logging.getLogger().removeHandler(tli_log_handler)
                self._stop_workers(workers)

    def _run_cli_loop(self) -> None:
        self._logger.info("CLI mode active. Press Ctrl+C to stop.")
        while True:
            time.sleep(1.0)

    def _run_tli(
        self,
        controller: TliController,
        sources: list[CameraSource],
        storage: StorageAdapter,
    ) -> None:
        remote_backend = (
            self._settings.storage.remote.backend
            if self._settings.storage.remote.enabled
            else "none"
        )
        status = TliStatus(
            mode=self._settings.app.mode,
            active_sources=[source.source_id for source in sources],
            model_name=self._settings.yolo.model_name,
            local_storage=str(storage.root_dir()),
            remote_storage=remote_backend,
            project_name="HorusEye",
            last_event="runtime_started",
        )
        controller.mark_event("runtime started")
        controller.run_live(status=status, refresh_seconds=self._settings.app.poll_interval_seconds)

    def _make_tli_frame_observer(
        self,
        controller: TliController,
    ) -> Callable[[FrameEvent], None]:
        def _observer(event: FrameEvent) -> None:
            controller.push_camera_frame(event.source_id, event.frame)

        return _observer

    def _attach_tli_log_handler(self, controller: TliController) -> TliLogHandler:
        handler = TliLogHandler(controller)
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        )
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        return handler

    def _make_tli_artifact_observer(
        self,
        controller: TliController,
    ) -> Callable[[DetectionArtifact, np.ndarray], None]:
        def _observer(
            artifact: DetectionArtifact,
            annotated_frame: np.ndarray,
        ) -> None:
            controller.push_processed_result(artifact, annotated_frame)

        return _observer

    def _ensure_sources(self) -> list[CameraSource]:
        if not self._force_probe:
            return [
                CameraSource(source_id=f"cfg-{index}", source_ref=source_ref, source_type="usb")
                for index, source_ref in enumerate(self._settings.camera.sources)
            ]

        self._logger.info("Running camera probe workflow.")
        probe_service = CameraProbeService()
        sources = probe_service.probe(
            max_usb_index=self._settings.camera.probe_max_usb_index,
            enable_picam=self._settings.camera.enable_picam,
        )
        if not sources:
            self._logger.warning("No active cameras detected during probe workflow.")
            return []
        self._settings.camera.sources = [source.source_ref for source in sources]
        self._config_manager.save(self._settings)
        return sources

    def _build_queue_transport(
        self,
        backend: str,
        maxsize: int,
    ) -> QueueTransport[FrameEvent] | QueueTransport[MotionEvent]:
        if backend == "thread":
            return ThreadQueueTransport(maxsize=maxsize)
        if backend == "process":
            return ProcessQueueTransport(maxsize=maxsize)
        if backend == "remote":
            endpoint = self._settings.storage.remote.api_base_url or "remote://queue"
            return RemoteQueueTransport(endpoint=endpoint)
        raise ValueError(f"Unsupported queue backend {backend!r}.")

    def _build_storage_adapter(self) -> StorageAdapter:
        local = LocalStorageAdapter(self._settings.storage.local_dir)
        if not self._settings.storage.remote.enabled:
            return local

        remote_config = self._settings.storage.remote
        remote_backend: RemoteStorageAdapter
        if remote_config.backend == "samba":
            remote_backend = SambaStorageAdapter(remote_config.destination)
        elif remote_config.backend == "gdrive":
            remote_backend = GoogleDriveStorageAdapter(remote_config.destination)
        elif remote_config.backend == "onedrive":
            remote_backend = OneDriveStorageAdapter(remote_config.destination)
        elif remote_config.backend == "amazon":
            remote_backend = AmazonDriveStorageAdapter(remote_config.destination)
        else:
            raise ValueError(f"Unsupported remote storage backend {remote_config.backend!r}.")

        return remote_backend

    def _stop_workers(self, workers: list[PollingWorker | MotionWorker | YoloWorker]) -> None:
        for worker in workers:
            worker.stop()
        for worker in workers:
            worker.join(timeout=2.0)
