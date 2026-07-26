# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Validate script alignment across platforms."""

from __future__ import annotations

from pathlib import Path


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _assert_contains(path: Path, needle: str) -> None:
    content = _read(path)
    if needle not in content:
        raise RuntimeError(f"{path} must contain '{needle}'.")


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    checks = [
        (root / "scripts" / "windows" / "commands" / "deploy-release.ps1", ".SYNOPSIS"),
        (root / "scripts" / "windows" / "commands" / "deploy-release.ps1", ".PARAMETER Targets"),
        (root / "scripts" / "linux" / "commands" / "deploy-release.sh", "SYNOPSIS"),
        (root / "scripts" / "linux" / "commands" / "deploy-release.sh", "--help"),
        (root / "scripts" / "macos" / "commands" / "deploy-release.sh", "SYNOPSIS"),
        (root / "scripts" / "macos" / "commands" / "deploy-release.sh", "--help"),
        (root / "scripts" / "linux" / "commands" / "sync-venv.sh", "SYNOPSIS"),
        (root / "scripts" / "macos" / "commands" / "sync-venv.sh", "SYNOPSIS"),
        (root / "scripts" / "windows" / "commands" / "sync-venv.ps1", ".SYNOPSIS"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_python_devenv.sh", "Python development environment"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_python_devenv.sh", "Python development environment"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_python_devenv.ps1", "Python development environment"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_copilot_cli.sh", "@github/copilot"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_copilot_cli.sh", "@github/copilot"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_copilot_cli.ps1", "@github/copilot"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_homebrew.sh", "Homebrew"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_homebrew.sh", "Homebrew"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_homebrew.ps1", "Homebrew"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_scoop.sh", "not supported"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_scoop.sh", "not supported"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_scoop.ps1", "Scoop"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_chocolatey.ps1", "Chocolatey"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_pycharm.sh", "PyCharm"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_pycharm.sh", "PyCharm"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_pycharm.ps1", "PyCharm"),
        (root / "scripts" / "linux" / "setup" / "setup_devenv.sh", 'CONTAINER_ENGINE="podman"'),
        (root / "scripts" / "macos" / "setup" / "setup_devenv.sh", 'CONTAINER_ENGINE="podman"'),
        (root / "scripts" / "windows" / "setup" / "setup_devenv.ps1", '[string]$ContainerEngine = "podman"'),
        (root / "scripts" / "linux" / "setup" / "setup_devenv.sh", "--no-pycharm"),
        (root / "scripts" / "macos" / "setup" / "setup_devenv.sh", "--no-pycharm"),
        (root / "scripts" / "windows" / "setup" / "setup_devenv.ps1", ".PARAMETER NoPyCharm"),
        (root / "scripts" / "linux" / "setup" / "modules" / "install_vscode_ai_extensions.sh", "pi.dev"),
        (root / "scripts" / "macos" / "setup" / "modules" / "install_vscode_ai_extensions.sh", "pi.dev"),
        (root / "scripts" / "windows" / "setup" / "modules" / "install_vscode_ai_extensions.ps1", "pi.dev"),
        (root / "scripts" / "linux" / "common" / "common.sh", "source \"${SCRIPT_DIR}/lib/logging.sh\""),
        (root / "scripts" / "macos" / "common" / "common.sh", "source \"${SCRIPT_DIR}/lib/logging.sh\""),
        (root / "scripts" / "windows" / "common" / "common.ps1", ". \"$commonRoot\\lib\\packages.ps1\""),
        (root / "scripts" / "linux" / "commands" / "sync-venv.sh", "bootstrap_uv_toolchain.sh"),
        (root / "scripts" / "macos" / "commands" / "sync-venv.sh", "bootstrap_uv_toolchain.sh"),
        (root / "scripts" / "windows" / "commands" / "sync-venv.ps1", "bootstrap_uv_toolchain.ps1"),
    ]
    for path, needle in checks:
        _assert_contains(path, needle)
    print("Script alignment validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
