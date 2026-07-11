# AGENTS.md — HorusEye AI Platform

> Project-level instructions for AI agents (Pi, Copilot, Codex, Claude, etc.) working in this repository.

## 🧩 Project Overview

**HorusEye AI Platform** — Python 3.11+ edge-ready AI vision system for camera probing, motion detection, YOLO inference, and multi-backend storage.

- **Package name:** `edge-vision-platform` | **Module:** `edge_vision`
- **Entry points:** `horuseye` / `edge-vision`
- **Target hardware:** Raspberry Pi Zero 2W (ARM64) + x86_64
- **Deployment:** Docker multi-stage container or PyInstaller onefile executable
- **Config:** TOML (`config/settings.toml`)

---

## ⚡ Essential Commands

```bash
# Environment — always use uv
uv sync --group dev                                        # install all dev deps
uv run pytest                                              # run all tests
uv run pytest --cov=src/edge_vision --cov-report=term-missing  # with coverage
uv run ruff check src/ tests/                              # lint
uv run ruff format src/ tests/                             # format
uv run mypy                                                # type-check (strict)

# Run
uv run horuseye --help          # CLI mode
uv run horuseye --mode cli      # explicit CLI
uv run horuseye                 # TLI interactive mode (no args)
uv run python -m edge_vision    # run as module

# Build
uv run pyinstaller horuseye.spec           # standard binary
uv run pyinstaller edge-vision.spec        # edge binary
docker build -t horuseye:latest .          # Docker (x86_64)
docker buildx build --platform linux/arm64 -t horuseye:arm64 .  # ARM64
```

---

## 🗂️ Source Layout

```
src/edge_vision/
├── __main__.py          # entry point
├── app.py               # AppOrchestrator (top-level orchestration)
├── cli.py               # CLI argument parser
├── tli.py               # TLI interactive mode (rich-based)
├── types.py             # shared dataclasses and type aliases
├── camera/
│   └── probe.py         # CameraProbeService (USB + PiCam detection)
├── config/
│   ├── manager.py       # ConfigManager (TOML loader + validation)
│   └── schema.py        # Pydantic-like config schema
├── pipeline/
│   ├── polling.py       # PollingWorker (frame producer thread)
│   ├── motion.py        # MotionDetector (OpenCV background subtraction)
│   ├── motion_worker.py # MotionWorker (consumer thread)
│   ├── yolo_worker.py   # YoloWorker (YOLO inference thread)
│   ├── model_manager.py # ModelManager (YOLO model download + load)
│   └── queue_transport.py  # QueueTransport (thread/IPC/remote abstraction)
├── storage/
│   ├── base.py          # StorageBackend ABC
│   ├── local.py         # LocalStorageBackend
│   └── remote.py        # RemoteStorageBackend (Samba, GDrive, OneDrive adapters)
└── utils/
    ├── logging_utils.py  # structured logger factory
    ├── opencv_compat.py  # OpenCV version compatibility shims
    └── telemetry.py      # OpenTelemetry span helpers
```

---

## 🏗️ Architecture & Pipeline Flow

```
Camera → CameraProbeService → PollingWorker
                                    │
                             QueueTransport (thread/IPC/remote)
                                    │
                             MotionWorker ──[motion detected]──► YoloWorker
                                                                       │
                                                              StorageBackend
                                                           (local / remote)
```

- **Thread model:** each worker is a daemon thread; stop via `threading.Event`
- **Queue transport:** pluggable; backends: `thread` | `interprocess` | `remote`
- **Detection output:** annotated image + JSON metadata per detection event
- **Config-driven:** all thresholds, paths, model names, and backends set in `config/settings.toml`

---

## 📐 Engineering Standards

| Concern | Rule |
|---|---|
| Language | English only — code, comments, commits, docs |
| Style | PEP 8, 100-char line limit, type hints everywhere |
| Design | OOP-first, SOLID, strict SoC, dependency inversion |
| Errors | No silent failures; explicit error propagation + structured logging |
| Config | All runtime behaviour must be configurable via `config/settings.toml` |
| Headers | Every `.py` source file must start with the copyright header (see below) |
| Mypy | Strict mode; code must pass `uv run mypy` with 0 errors |
| Ruff | Code must pass `uv run ruff check` with 0 errors |

**Copyright header** (required on every source file):

```python
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
```

---

## 🌿 Git Workflow

- **Branches:** `main` (stable releases) | `dev` (alpha) | `stable` (RC) | `feature/*` | `bugfix/*` | `hotfix/*`
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/) — `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`, `perf:`
- **Versioning:** GitVersion / SemVer — auto-incremented; never manually set `version` in `pyproject.toml`
- **Hooks:** `pre-commit` runs lint + mypy + tests; `commit-msg` enforces conventional format
- **PRs:** Required for `main` and `stable`; direct push to `main` is forbidden

---

## 🧪 Testing Rules

- Tests under `tests/` **only** — never inline in `src/`
- File naming: `test_<component>.py`
- Cover each service/worker class with unit tests
- Include integration test for full pipeline: probe → motion → YOLO → storage
- Include edge profile tests: limited resources, low FPS, small queue
- Mock camera captures and YOLO in unit tests; use real deps only in integration tests
- No `conftest.py` fixtures that couple tests to global state
- Coverage target: **≥80%** on `src/edge_vision/`
- Run: `uv run pytest` — must exit 0 before any PR is merged

---

## 🐳 Docker & Edge Constraints

- Multi-stage Dockerfile required; final stage must be minimal (`python:3.11-slim` or similar)
- Dev/test deps **must not** appear in the final stage
- ARM64 + AMD64 compatible — use `buildx` for cross-compilation
- No camera hardware required for unit tests (mock frames)
- Edge memory budget: assume ≤512 MB RAM available; avoid large in-memory buffers

---

## 🔒 Safety Rules for Agents

> Agents MUST follow these rules without exception.

- **NEVER** commit directly to `main` or `stable`
- **NEVER** disable mypy strict mode or ruff rules without explicit user approval
- **NEVER** add dependencies without updating `pyproject.toml` and running `uv lock`
- **DO NOT** skip type annotations to bypass mypy — fix the actual types
- **DO NOT** use `# type: ignore` without an inline explanation of why
- **DO NOT** silently catch broad exceptions (`except Exception:`) without re-raising or logging
- **DO NOT** hardcode paths; always use `pathlib.Path` and config-driven values
- **ALWAYS** run `uv run pytest` before claiming a fix is complete
- **ALWAYS** run `uv run ruff check src/ tests/` before marking a task done
- **ALWAYS** run `uv run mypy` before marking a PR ready

---

## ✅ Verification Gate

Before marking any task, fix, or feature **done**, confirm all of the following:

```
[ ] uv run pytest                  → 0 failures, 0 errors
[ ] uv run ruff check src/ tests/  → no issues
[ ] uv run mypy                    → no errors
[ ] Copyright header present in every new/modified .py file
[ ] Conventional commit message used
```

---

## 📚 Key Documentation

| File | Purpose |
|---|---|
| `docs/ARCHITECTURE.md` | System architecture deep-dive |
| `docs/CLI_TLI.md` | CLI and TLI usage reference |
| `docs/DEVELOPMENT_WORKFLOW.md` | Dev setup, hooks, scripts |
| `docs/GITFLOW_RELEASE.md` | Branch strategy and release process |
| `docs/TASK_PLAN.md` | Roadmap and active task list |
| `config/settings.example.toml` | Canonical config reference |
| `.github/copilot-instructions.md` | Extended Copilot-specific instructions |
