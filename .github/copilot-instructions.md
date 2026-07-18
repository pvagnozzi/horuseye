# 🤖 Copilot Instructions — Edge Vision Platform (Python)

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--stage-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-brightgreen)
![Target](https://img.shields.io/badge/Target-Edge%20(Raspberry%20Pi%20Zero%202W)-6f42c1)

> **Scope:** Professional Python edge system for motion detection and YOLO-based image analysis, containerized with Docker and deployable on Raspberry Pi Zero 2W.

## 🎯 Product Direction

The system must:
- Use **Python + OOP + SOLID** architecture.
- Run in Docker on edge devices (including Raspberry Pi Zero 2W).
- Support **CLI** mode and **TLI** mode (if started without parameters).
- Use **OpenCV**, **TensorFlow**, and **YOLO**.
- Use configurable **multithreading** pipelines.
- Detect motion, save snapshots, and process detections with YOLO.
- Produce annotated output image and matching detection metadata (`.json`).
- Support local and remote storage backends (Samba, Google Drive, OneDrive, Amazon Drive-compatible adapters).

## 🧱 Project Structure (mandatory)

```text
.
├── src/                    # Application source code
├── tests/                  # Unit/integration/performance tests
├── docs/                   # Technical and user documentation (.md only)
├── scripts/
│   ├── windows/            # PowerShell scripts
│   ├── macos/              # zsh/bash scripts
│   └── linux/              # bash scripts
└── .github/
    └── copilot-instructions.md
```

## 🧭 Engineering Standards

1. **Language:** All code, comments, commits, and docs in English.
2. **Style:** Follow PEP 8, type hints, dataclasses where appropriate, clear naming.
3. **Design:** OOP-first, strict separation of concerns, dependency inversion.
4. **Errors:** No silent failures; use explicit error propagation and structured logging.
5. **Config-first:** All runtime behavior must be configurable through config + CLI/TLI override.
6. **Docs:** Every README/document must be `.md` with professional structure, badges, and diagrams.

## ⚖️ Legal Header Requirement

All source files must include a file header:

```python
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
```

## 🧩 Required Runtime Components

- **Config Manager**
  - Single configuration file (YAML or TOML recommended).
  - If config missing at startup, trigger camera probing workflow.
- **Camera Probe Service**
  - Probe USB and PiCam sources.
  - Keep only active cameras that return valid frames.
- **Polling Thread**
  - Poll configured sources at configurable intervals.
  - Push frames/events into queues for downstream processing.
- **Motion Detection Service**
  - Fully configurable thresholds/ROI/background strategy.
  - On motion event, save frame to storage (local/remote).
- **YOLO Processing Thread**
  - Consume queued frames.
  - Model selectable via CLI/config (`default: yolo11`).
  - Auto-download missing model to local model cache directory.
  - Generate:
    - Annotated image
    - JSON report with labels, confidence, bbox, timestamp, source ID
- **Storage Abstraction**
  - Interface + adapters for local and remote backends.
- **UI Layer**
  - CLI for automation and headless deployments.
  - TLI for interactive use with professional theme and real-time views (raw + YOLO).

## 🔁 Queue & Exchange Architecture

Define a transport abstraction to support:
- In-thread queue
- Inter-process queue
- Remote queue transport

Use a common message contract for frame and detection payloads.

## 🧪 Testing Rules

- Tests under `tests/` only.
- Include unit tests for each service class.
- Add integration tests for end-to-end pipeline (probe → motion → YOLO → storage).
- Include edge-device profile tests (limited resources, low FPS mode).

## 🐳 Docker & Edge Constraints

- Use multi-stage Docker builds.
- Keep final image minimal.
- Avoid unnecessary runtime dependencies.
- Provide ARM-compatible build scripts (amd64 + arm64).

## 🚀 Tooling Standard: `uv`

- Python environment management must use `uv`.
- Dependency install, sync, test, and run scripts must reference `uv`.
- Place setup scripts by OS in `scripts/windows`, `scripts/macos`, `scripts/linux`.

## 🧠 Copilot Execution Rules

When implementing features:
1. Start from config schema and interfaces.
2. Implement one component class at a time.
3. Keep thread orchestration explicit and testable.
4. Keep all side effects behind adapters (camera, storage, model download, remote queue).
5. Update docs with architecture diagrams when behavior changes.
