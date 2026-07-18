# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""YOLO processing thread for motion events."""

from __future__ import annotations

import json
import logging
import queue
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

from edge_vision.pipeline.model_manager import ModelManager
from edge_vision.pipeline.queue_transport import QueueTransport
from edge_vision.storage.base import StorageAdapter
from edge_vision.types import Detection, DetectionArtifact, MotionEvent
from edge_vision.utils.opencv_compat import cv2
from edge_vision.utils.telemetry import TelemetryManager


class YoloWorker(threading.Thread):
    """Consume motion events and produce detection artifacts."""

    def __init__(
        self,
        queue_transport: QueueTransport[MotionEvent],
        model_manager: ModelManager,
        output_dir: Path,
        storage_adapter: StorageAdapter,
        confidence: float,
        model_name: str | None = None,
        artifact_observer: (
            Callable[[DetectionArtifact, np.ndarray], None] | None
        ) = None,
        telemetry: TelemetryManager | None = None,
    ) -> None:
        super().__init__(name="yolo-worker", daemon=True)
        self._queue_transport = queue_transport
        self._model_manager = model_manager
        self._output_dir = output_dir
        self._storage_adapter = storage_adapter
        self._confidence = confidence
        self._model_name = model_name
        self._artifact_observer = artifact_observer
        self._telemetry = telemetry or TelemetryManager(enabled=False)
        self._stop_event = threading.Event()
        self._model: Any | None = None
        self._logger = logging.getLogger(self.__class__.__name__)

    def run(self) -> None:
        self._logger.info("YOLO worker started.")
        try:
            model_path = self._model_manager.ensure_model(self._model_name)
            self._model = self._load_model(model_path)
            self._output_dir.mkdir(parents=True, exist_ok=True)
        except (RuntimeError, ValueError, OSError):
            self._logger.exception("YOLO worker failed during initialization.")
            return

        while not self._stop_event.is_set():
            try:
                motion_event = self._queue_transport.get(timeout_seconds=1.0)
            except queue.Empty:
                continue
            with self._telemetry.span(
                "yolo.process_event",
                attributes={"source.id": motion_event.source_id},
            ):
                try:
                    artifact, annotated_frame = self._process_motion_event(motion_event)
                    self._storage_adapter.store(artifact)
                    if self._artifact_observer is not None:
                        self._artifact_observer(artifact, annotated_frame)
                except (RuntimeError, ValueError, OSError):
                    self._logger.exception(
                        "YOLO processing failed for source %s.",
                        motion_event.source_id,
                    )
                    continue
        self._logger.info("YOLO worker stopped.")

    def stop(self) -> None:
        self._stop_event.set()

    def _load_model(self, model_path: Path) -> Any:
        try:
            from ultralytics import YOLO  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "ultralytics is required for YOLO inference. "
                "Install optional dependency group 'ai'."
            ) from exc
        return YOLO(str(model_path))

    def _process_motion_event(
        self,
        event: MotionEvent,
    ) -> tuple[DetectionArtifact, np.ndarray]:
        if self._model is None:
            raise RuntimeError("YOLO model is not initialized.")
        if not hasattr(cv2, "imwrite"):
            raise RuntimeError("OpenCV is required to write YOLO artifacts.")

        results = self._model(event.frame, conf=self._confidence, verbose=False)
        if not results:
            raise RuntimeError("YOLO inference returned an empty result set.")
        result = results[0]
        detections = self._extract_detections(result)
        plotted = self._annotate_detections(event.frame, detections)

        timestamp_token = event.timestamp_utc.replace(":", "-")
        source_dir = self._output_dir / event.source_id
        source_dir.mkdir(parents=True, exist_ok=True)

        original_path = source_dir / f"{timestamp_token}_original.jpg"
        annotated_path = source_dir / f"{timestamp_token}_yolo.jpg"
        json_path = source_dir / f"{timestamp_token}.json"

        if not cv2.imwrite(str(original_path), event.frame):
            raise RuntimeError(f"Failed to write original frame {original_path}.")
        if not cv2.imwrite(str(annotated_path), plotted):
            raise RuntimeError(f"Failed to write annotated frame {annotated_path}.")

        metadata = {
            "source_id": event.source_id,
            "timestamp_utc": event.timestamp_utc,
            "detections": [
                {
                    "label": det.label,
                    "confidence": det.confidence,
                    "bbox_xyxy": det.bbox_xyxy,
                }
                for det in detections
            ],
        }
        json_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

        artifact = DetectionArtifact(
            source_id=event.source_id,
            timestamp_utc=event.timestamp_utc,
            original_path=original_path,
            annotated_path=annotated_path,
            json_path=json_path,
            metadata=metadata,
        )
        return artifact, plotted

    def _extract_detections(self, result: Any) -> list[Detection]:
        detections: list[Detection] = []
        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0].item())
            label = names.get(cls_id, str(cls_id)) if isinstance(names, dict) else str(cls_id)
            conf = float(box.conf[0].item())
            xyxy_raw = box.xyxy[0].tolist()
            if len(xyxy_raw) != 4:
                self._logger.warning(
                    "Skipping malformed detection bbox with %d coordinates.",
                    len(xyxy_raw),
                )
                continue
            bbox_xyxy = (
                float(xyxy_raw[0]),
                float(xyxy_raw[1]),
                float(xyxy_raw[2]),
                float(xyxy_raw[3]),
            )
            detections.append(Detection(label=label, confidence=conf, bbox_xyxy=bbox_xyxy))
        return detections

    def _annotate_detections(self, frame: Any, detections: list[Detection]) -> Any:
        if not hasattr(cv2, "rectangle") or not hasattr(cv2, "putText"):
            raise RuntimeError("OpenCV drawing primitives are required for YOLO annotation.")
        plotted = frame.copy()
        text_y_floor = 18
        for detection in detections:
            x1, y1, x2, y2 = detection.bbox_xyxy
            pt1 = (int(round(x1)), int(round(y1)))
            pt2 = (int(round(x2)), int(round(y2)))
            cv2.rectangle(plotted, pt1, pt2, (0, 255, 255), 2)
            label_text = f"{detection.label} {detection.confidence * 100:.1f}%"
            text_origin = (pt1[0], max(text_y_floor, pt1[1] - 8))
            cv2.putText(
                plotted,
                label_text,
                text_origin,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 255),
                2,
            )
        return plotted
