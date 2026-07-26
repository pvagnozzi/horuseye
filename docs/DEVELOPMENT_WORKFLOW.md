# 🛠️ Development Workflow

## 🎯 Purpose

Define the day-to-day engineering flow for HorusEye across feature work, validation, and release.

## 📌 Summary

HorusEye uses a GitFlow branch model with two automated CI/CD paths:

- **PR open/update** → lint, version computation, and test execution
- **Merged PR close** → multi-platform packaging and GitHub Release publication

## 📚 Index

1. Branch model
2. Local development flow
3. Development environment bootstrap
4. Dependency model
5. Local test execution in devcontainer
6. Pull request pipeline
7. Release pipeline
8. GitVersion build numbering

## 🌿 Branch Model

Primary branches:

- `main` for production-ready changes
- `dev` for integration work
- `stable` for release hardening

Supporting branches:

- `feature/*`
- `hotfix/*`
- `pull/*` / `pr/*`

## 🔄 Local Development Flow

1. Work from a feature branch.
2. Sync against `dev` or `stable` as appropriate.
3. Run OS bootstrap script:
   - Linux: `bash scripts/linux/setup/setup_devenv.sh`
   - macOS: `bash scripts/macos/setup/setup_devenv.sh`
   - Windows: `pwsh -File scripts/windows/setup/setup_devenv.ps1`
4. Run `uv run pytest` and `uv run ruff check src tests scripts`.
5. Open a PR for CI validation.

## 🧰 Development Environment Bootstrap

Bootstrap scripts are idempotent, modular, and include help/synopsis, colored output, and privilege elevation where required.

- Linux/macOS: install Homebrew, VS Code, VS Code AI extensions (`GitHub.copilot`, `GitHub.copilot-chat`, `pi.dev`), GitHub Desktop, Docker (default) or Podman, Node.js/npm, GitHub Copilot CLI, devcontainer CLI, Python + uv, Oh My Posh + `M365Princess`. Scoop step is an explicit no-op on these platforms.
- Windows: install Chocolatey, Scoop, WSL Ubuntu + Homebrew inside WSL, VS Code, VS Code AI extensions (`GitHub.copilot`, `GitHub.copilot-chat`, `pi.dev`), GitHub Desktop, Docker Desktop (default) or Podman Desktop, Node.js/npm, GitHub Copilot CLI, devcontainer CLI, Python + uv, Oh My Posh, Hyper-V
- Windows PowerShell installer: `scripts\windows\commands\install-powershell.bat`

Reusable shared helpers are under:

- `scripts/linux/common/common.sh`
- `scripts/macos/common/common.sh`
- `scripts/windows/common/common.ps1`

Container engine selection:

- Linux/macOS: `--container-engine docker|podman`
- Windows: `-ContainerEngine docker|podman`

## 📦 Dependency Model

Dependencies are split into:

- `requirements.txt` for runtime/base packages
- `requirements-dev.txt` for development tools (includes runtime via `-r requirements.txt`)

Devcontainer setup is executed via:

- `.devcontainer/scripts/setup_env.sh`
- `.devcontainer/scripts/setup-dev.sh`

Local Python virtual environment bootstrap/update via `uv`:

- Linux: `bash scripts/linux/commands/sync-venv.sh`
- macOS: `bash scripts/macos/commands/sync-venv.sh`
- Windows: `pwsh -File scripts/windows/commands/sync-venv.ps1`

PyCharm shared debug configuration:

- `.run/HorusEye__Debug_with_sync_venv.run.xml`
- Runs `scripts/python/run_sync_venv.py` before the debug launch.
- Use **HorusEye — Debug (sync venv)** as your debug configuration.

## 🧪 Local Test Execution in Devcontainer

Use OS wrappers to run tests inside devcontainer and write reports under `reports/tests`:

- Linux: `bash scripts/linux/commands/run-tests.sh`
- macOS: `bash scripts/macos/commands/run-tests.sh`
- Windows: `pwsh -File scripts/windows/commands/run-tests.ps1`

Output reports:

- `reports/tests/junit.xml`
- `reports/tests/coverage.xml`
- `reports/tests/pytest.log`

## 🧪 Pull Request Pipeline

`pr-tests.yml` runs automatically on PR open, reopen, synchronize, and ready-for-review:

1. checkout full history
2. compute GitVersion
3. validate script alignment via `scripts/python/validate_scripts.py`
4. run Ruff
5. run the full test suite

## 🚀 Release Pipeline

`release-on-pr-close.yml` runs when a PR is merged and closed:

1. compute release version with GitVersion
2. build Windows, Linux, and macOS executables
3. package platform installers
4. publish artifacts to GitHub Release

Local release wrappers (`scripts/*/commands/deploy-release.*`) dispatch the release workflow from inside the devcontainer instead of the host runtime.

## 🔢 GitVersion Build Numbering

GitVersion is configured for continuous deployment with branch-specific weights and file-version formatting. This gives every build a monotonically increasing version component while preserving GitFlow semantics.

## ✅ Quality Gates

No merge should bypass:

- style checks
- automated tests
- version computation
- release packaging validation
