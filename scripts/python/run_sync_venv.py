# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Run the OS-specific sync-venv command for IDE pre-launch hooks."""

from __future__ import annotations

import platform
import subprocess
from pathlib import Path


def _build_command(repo_root: Path) -> list[str]:
    system = platform.system().lower()
    if system == "windows":
        script = repo_root / "scripts" / "windows" / "commands" / "sync-venv.ps1"
        return [
            "pwsh",
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(script),
        ]
    if system == "darwin":
        script = repo_root / "scripts" / "macos" / "commands" / "sync-venv.sh"
        return ["bash", str(script)]
    script = repo_root / "scripts" / "linux" / "commands" / "sync-venv.sh"
    return ["bash", str(script)]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    command = _build_command(repo_root)
    subprocess.run(command, cwd=repo_root, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
