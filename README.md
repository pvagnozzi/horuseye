# 👁️ HorusEye AI Platform

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/Package%20Manager-uv-7C3AED)
![Docker](https://img.shields.io/badge/Docker-Multi--stage-2496ED?logo=docker&logoColor=white)
![Edge](https://img.shields.io/badge/Edge-Raspberry%20Pi%20Zero%202W-CC0000)
![Status](https://img.shields.io/badge/Status-Production%20Pipeline-brightgreen)
![GitFlow](https://img.shields.io/badge/GitFlow-main%20%7C%20dev%20%7C%20stable-2EA043)
![Versioning](https://img.shields.io/badge/GitVersion-SemVer-1F6FEB)
![PR Tests](https://img.shields.io/badge/CI-PR%20Tests-blue)
![Release](https://img.shields.io/badge/CD-Release%20on%20PR%20Close-purple)

> Professional edge-ready Python system for camera probing, motion detection, YOLO inference, and multi-backend storage.

![HorusEye Logo](assets/branding/horuseye-logo.svg)

## 🧩 Core Features

- ✅ Camera probing (USB + PiCam)
- ✅ Config-driven motion detection
- ✅ Multithreaded frame polling and processing
- ✅ YOLO annotated outputs + JSON detections
- ✅ Local and remote storage abstraction
- ✅ CLI + modern multi-window TLI dashboard
- ✅ Detailed logging and OpenTelemetry-ready telemetry

## 🔖 Git Tags and Versioning

- GitVersion is configured in `GitVersion.yml` with GitFlow branches and auto-incremented build metadata:
  - `main` → stable patch releases
  - `dev` → alpha pre-releases
  - `stable` → rc pre-releases
- Release tags are generated as `v<SemVer>` by the release pipeline.

## 🗂️ Repository Layout

```text
src/        -> source code
tests/      -> tests
docs/       -> markdown documentation
scripts/    -> setup/build scripts by OS
.githooks/  -> commit and quality hooks
.github/    -> CI/CD workflows and Copilot instructions
```

## 🧰 Development Environment Setup

Use the idempotent setup scripts:

- Linux: `bash scripts/linux/setup/setup_devenv.sh`
- macOS: `bash scripts/macos/setup/setup_devenv.sh`
- Windows: `pwsh -File scripts/windows/setup/setup_devenv.ps1`
- Windows PowerShell bootstrap: `scripts\windows\commands\install-powershell.bat`

Shared reusable script fragments are under:

- `scripts/linux/common/common.sh`
- `scripts/macos/common/common.sh`
- `scripts/windows/common/common.ps1`

Container engine selection is supported:

- Linux/macOS: `--container-engine docker|podman`
- Windows: `-ContainerEngine docker|podman`

Installed/configured tooling:

- Visual Studio Code
- Visual Studio Code extensions: `GitHub.copilot`, `GitHub.copilot-chat`, `pi.dev`
- GitHub Desktop
- Homebrew (`brew`) on Linux/macOS and inside WSL Ubuntu on Windows
- Scoop (Windows only; Linux/macOS step is an explicit no-op)
- Chocolatey (`choco`) on Windows
- Docker (default) or Podman
- Node.js + npm
- GitHub Copilot CLI (`copilot-cli`)
- devcontainer CLI
- Python 3 + uv development environment
- Oh My Posh with `M365Princess` theme
- Windows only: WSL (Ubuntu) + Hyper-V support

## 📦 Dependency Files

- `requirements.txt` → runtime dependencies
- `requirements-dev.txt` → development dependencies (`-r requirements.txt` + dev tools)

For devcontainer lifecycle, dependency setup is managed by:

- `.devcontainer/scripts/setup_env.sh`
- `.devcontainer/scripts/setup-dev.sh`

To bootstrap/update the local `.venv` with `uv`:

- Linux: `bash scripts/linux/commands/sync-venv.sh`
- macOS: `bash scripts/macos/commands/sync-venv.sh`
- Windows: `pwsh -File scripts/windows/commands/sync-venv.ps1`

## 🏗️ High-Level Workflow

```mermaid
flowchart LR
    A[Camera Probe] --> B[Polling Thread]
    B --> C[Motion Detector]
    C -->|Motion Event| D[Queue Transport]
    D --> E[YOLO Worker]
    E --> F[Annotated Image]
    E --> G[Detection JSON]
    F --> H[Storage Adapter]
    G --> H
```

## 🖥️ CLI and TLI

### CLI

```bash
uv run horuseye --mode cli --config config/settings.toml
```

Key overrides:

- `--mode cli|tli`
- `--yolo-model yolo11n.pt`
- `--poll-interval 1.0`
- `--probe` (camera reprobe + config update)

### TLI

```bash
uv run horuseye --mode tli
```

The HorusEye TLI now includes:

- animated stylized ASCII logo header
- independent window panels with dedicated scrolling buffers
- bottom runtime log window
- center live camera previews rendered in real time
- modern `holo-vision` theme (default)

## 📚 Documentation

- `docs/CLI_TLI.md`
- `docs/ARCHITECTURE.md`
- `docs/AGENTS_SKILLS_MCP_HOOKS.md`
- `docs/TASK_PLAN.md`
- `docs/GITFLOW_RELEASE.md`
- `docs/DEVELOPMENT_WORKFLOW.md`

## 🚀 CI/CD

1. `pr-tests.yml` runs on PR open/update and executes GitVersion, script validation, lint, and tests.
2. `release-on-pr-close.yml` runs on merged PR close and publishes:
   - PyInstaller onefile executables for Windows/Linux/macOS
   - setup installers for all supported platforms
   - GitHub Release with all artifacts attached

## 🪝 Git Hooks

Install hooks once per clone:

- Linux: `bash scripts/linux/commands/install-hooks.sh`
- macOS: `bash scripts/macos/commands/install-hooks.sh`
- Windows: `pwsh -File scripts/windows/commands/install-hooks.ps1`

Hooks enforce script alignment, linting, typing, and tests before commit.

Validation and release orchestration Python scripts are under `scripts/python/`.

## 🧪 Local Tests in Devcontainer

Run tests inside devcontainer and generate reports in `reports/tests`:

- Linux: `bash scripts/linux/commands/run-tests.sh`
- macOS: `bash scripts/macos/commands/run-tests.sh`
- Windows: `pwsh -File scripts/windows/commands/run-tests.ps1`

Generated reports:

- `reports/tests/junit.xml`
- `reports/tests/coverage.xml`
- `reports/tests/pytest.log`

## 📦 Local Release Dispatch in Devcontainer

Deploy wrappers execute release dispatch from devcontainer (not host runtime):

- Linux: `bash scripts/linux/commands/deploy-release.sh`
- macOS: `bash scripts/macos/commands/deploy-release.sh`
- Windows: `pwsh -File scripts/windows/commands/deploy-release.ps1`

## 📈 Logging, Telemetry, and Modern TLI

- Detailed logs include service name, thread, module, and line number.
- OpenTelemetry tracing is supported via optional dependency group `telemetry`.
- TLI supports modern themes (`professional-dark`, `neon-night`, `amber-retro`), emoji, and ASCII header graphics.
- Runtime controls are available in `config/settings.toml` under `[app]`, `[tli]`, and `[telemetry]`.
