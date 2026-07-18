# 🏛️ HorusEye Architecture

## 🎯 Purpose

Provide a concise, implementation-aligned architecture baseline for HorusEye runtime, processing, and observability.

## 📌 Summary

HorusEye is a class-based, SOLID-oriented pipeline built around queue-driven workers.  
It captures camera frames, detects motion via background subtraction, runs YOLO inference on motion events, stores artifacts, and exposes real-time monitoring through TLI + OpenCV.

## 📚 Index

1. Component topology
2. Processing sequence
3. Motion detection model
4. Artifact lifecycle
5. Runtime visualization model

## 🧱 Component Topology

```mermaid
classDiagram
    class AppOrchestrator
    class ConfigManager
    class PollingWorker
    class MotionWorker
    class MotionDetector
    class YoloWorker
    class StorageAdapter
    class TliController
    class QueueTransport

    AppOrchestrator --> ConfigManager
    AppOrchestrator --> PollingWorker
    AppOrchestrator --> MotionWorker
    AppOrchestrator --> MotionDetector
    AppOrchestrator --> YoloWorker
    AppOrchestrator --> StorageAdapter
    AppOrchestrator --> TliController
    PollingWorker --> QueueTransport
    MotionWorker --> QueueTransport
    YoloWorker --> QueueTransport
```

## 🔄 Processing Sequence

1. polling worker captures frames from configured sources
2. motion worker applies background-subtraction detection per source
3. YOLO worker processes motion events
4. original + annotated + JSON artifacts are written
5. storage adapter persists artifacts to target backend
6. TLI/OpenCV surfaces are updated with live and processed state

## 🧠 Motion Detection Model

Motion detection uses background subtraction (`MOG2`) with source-isolated state:

- independent background model per camera
- independent frame-shape tracking per camera
- independent cooldown tracking per camera

This avoids cross-camera contamination in multi-camera scenarios.

## 🗃️ Artifact Lifecycle

For each motion-triggered YOLO event, HorusEye produces:

- `<timestamp>_original.jpg`
- `<timestamp>_yolo.jpg` (regions + label + confidence)
- `<timestamp>.json` (detection metadata)

Artifacts are first generated in `storage/processed/<source>/`, then persisted by the configured storage adapter.

## 🖥️ Runtime Visualization Model

Runtime visualization is split into:

- **TLI dashboard** for system state, configured camera list, processed metadata, and logs
- **OpenCV camera windows** per camera with synchronized split view:
  - left original frame
  - right YOLO processed frame
