# 🏛️ Architecture Overview

## 🎯 Purpose

Define the professional architecture baseline for the edge vision pipeline.

## 📌 Summary

The platform is class-based, SOLID-compliant, and split into independent components connected through queue abstractions. It supports local and remote execution constraints and remains fully configurable. The HorusEye TLI uses a modern multi-window dashboard with live camera previews and runtime log streaming.

## 🧱 Component Map

```mermaid
classDiagram
    class AppOrchestrator
    class ConfigManager
    class CameraProbeService
    class PollingWorker
    class MotionDetector
    class QueueTransport
    class YoloWorker
    class ModelManager
    class StorageAdapter
    class CliController
    class TliController

    AppOrchestrator --> ConfigManager
    AppOrchestrator --> CameraProbeService
    AppOrchestrator --> PollingWorker
    AppOrchestrator --> MotionDetector
    AppOrchestrator --> QueueTransport
    AppOrchestrator --> YoloWorker
    AppOrchestrator --> StorageAdapter
    AppOrchestrator --> CliController
    AppOrchestrator --> TliController
    YoloWorker --> ModelManager
```

## 🔄 Processing Pipeline

1. Probe cameras and register active sources.
2. Start polling worker at configured intervals.
3. Run motion detection on incoming frames.
4. Emit motion events to queue transport.
5. Process events with YOLO worker.
6. Persist outputs (image + JSON) through storage adapters.

## 🗃️ Artifacts

- Original frame snapshot
- YOLO annotated frame
- Detection JSON payload
- Operational logs and telemetry
- Live TLI camera preview buffers and panel logs
