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
        (root / "scripts" / "windows" / "deploy-release.ps1", ".SYNOPSIS"),
        (root / "scripts" / "windows" / "deploy-release.ps1", ".PARAMETER Targets"),
        (root / "scripts" / "linux" / "deploy-release.sh", "SYNOPSIS"),
        (root / "scripts" / "linux" / "deploy-release.sh", "--help"),
        (root / "scripts" / "macos" / "deploy-release.sh", "SYNOPSIS"),
        (root / "scripts" / "macos" / "deploy-release.sh", "--help"),
    ]
    for path, needle in checks:
        _assert_contains(path, needle)
    print("Script alignment validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

