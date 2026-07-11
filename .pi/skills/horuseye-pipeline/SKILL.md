---
name: "horuseye-pipeline"
description: "HorusEye pipeline architecture patterns: how to add/modify workers, transports, storage backends, and camera sources in the edge_vision threading pipeline."
version: 1
created: "2026-07-11"
---

## When to Use

Use when modifying, extending, or debugging the core processing pipeline:
adding a new worker, changing the queue transport, adding a storage backend,
modifying motion/YOLO processing, or tracing a threading issue.

## Pipeline Architecture

```
CameraProbeService  (camera/probe.py)
        │
        ▼
PollingWorker       (pipeline/polling.py)     ← producer thread
        │  frame messages via QueueTransport
        ▼
QueueTransport      (pipeline/queue_transport.py)  ← pluggable
        │
        ▼
MotionWorker        (pipeline/motion_worker.py)    ← consumer thread
        │  detection events (if motion found)
        ▼
YoloWorker          (pipeline/yolo_worker.py)      ← inference thread
        │  annotated frame + DetectionResult
        ▼
StorageBackend      (storage/base.py → local.py / remote.py)
```

All workers follow the same lifecycle contract:
- Constructor accepts `stop_event: threading.Event` and config
- `start()` → spawns daemon thread
- `stop()` → sets stop_event; join with timeout

## Adding a New Worker

1. Create `src/edge_vision/pipeline/<name>_worker.py`.
2. Add copyright header.
3. Implement class inheriting `BaseWorker` (or matching the same lifecycle protocol).
4. Accept `stop_event: threading.Event` and a typed config dataclass.
5. Wire input/output through `QueueTransport` — never use direct threading.Queue.
6. Add unit test in `tests/test_<name>_worker.py` with mocked input queue.
7. Register in `AppOrchestrator` (`app.py`).

## Adding a Storage Backend

1. Create `src/edge_vision/storage/<name>.py`.
2. Implement `StorageBackend` ABC from `storage/base.py`.
3. All methods must be typed; accept `DetectionResult` from `types.py`.
4. Add unit test in `tests/test_storage_adapters.py`.
5. Register the backend name in `config/schema.py` and `storage/__init__.py`.

## Config Schema Pattern

All new config sections go in `config/schema.py` as a frozen dataclass:
```python
@dataclass(frozen=True)
class MyConfig:
    enabled: bool = True
    threshold: float = 0.5
```
Load via `ConfigManager.get_section("mysection", MyConfig)`.

## Key Types (types.py)

- `FramePayload` — raw frame from camera with timestamp and source id
- `MotionEvent` — triggered motion region with bounding box
- `DetectionResult` — YOLO output: class, confidence, bbox, annotated frame path

## QueueTransport

Transport backends are configured in `config/settings.toml` under `[queue]`:
```toml
[queue]
backend = "thread"   # thread | interprocess | remote
maxsize = 128
```

Do not import `queue.Queue` directly in workers — always go through `QueueTransport`.

## Thread Safety Rules

- Workers read from their input transport and write to their output transport only.
- Never share mutable state between workers directly; use message passing.
- Use `threading.Event` for stop signals — never `Thread.daemon = True` + os._exit.
- Log thread name in every log line: `logger.info("[%s] ...", threading.current_thread().name)`

## Telemetry Integration

Wrap any significant operation with a span:
```python
from edge_vision.utils.telemetry import get_tracer
tracer = get_tracer(__name__)

with tracer.start_as_current_span("yolo.infer"):
    result = model(frame)
```
Telemetry is a no-op when `[telemetry] enabled = false` in settings.

## Pitfalls

- Never block a worker thread on I/O without a timeout; it prevents clean shutdown.
- YOLO model loading is slow (~2–5 s on edge); always do it in `ModelManager.__init__`, not per-frame.
- OpenCV `VideoCapture` is NOT thread-safe; always read frames in the polling thread only.
- `rich` (TLI) must not be called from worker threads; use a thread-safe log queue or the logger.
- `storage/remote.py` requires the `remote` optional dep group; guard with try/import.

## Verification

After modifying pipeline components:
```bash
uv run pytest tests/test_pipeline_integration.py -v
uv run pytest tests/test_workers.py -v
uv run mypy
```
