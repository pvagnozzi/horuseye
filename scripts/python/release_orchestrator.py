# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Unified release orchestrator used by all platform wrappers."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

VALID_TARGETS = ("windows", "linux", "macos")


def _parse_targets(raw_targets: str) -> list[str]:
    normalized = [part.strip().lower() for part in raw_targets.split(",") if part.strip()]
    if not normalized or "all" in normalized:
        return list(VALID_TARGETS)
    invalid = [target for target in normalized if target not in VALID_TARGETS]
    if invalid:
        raise ValueError(f"Unsupported targets: {', '.join(invalid)}")
    return normalized


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release_orchestrator",
        description=(
            "SYNOPSIS: Trigger cross-platform release build for windows/linux/macos from any host."
        ),
    )
    parser.add_argument(
        "--targets",
        default="all",
        help="Comma-separated targets: all|windows|linux|macos (default: all).",
    )
    parser.add_argument(
        "--ref",
        default="",
        help="Git reference to build (branch/tag/SHA). Empty means repository default branch.",
    )
    parser.add_argument(
        "--workflow",
        default="release-on-pr-close.yml",
        help="GitHub Actions workflow file name to dispatch.",
    )
    return parser


def _run_gh_workflow_dispatch(workflow: str, ref: str, targets: list[str]) -> int:
    if shutil.which("gh") is None:
        print("ERROR: GitHub CLI 'gh' is required to trigger cross-platform release workflow.")
        print("Install it from https://cli.github.com/ and authenticate with 'gh auth login'.")
        return 2

    dispatch_targets = ",".join(targets)
    command = [
        "gh",
        "workflow",
        "run",
        workflow,
        "-f",
        f"targets={dispatch_targets}",
    ]
    if ref:
        command.extend(["--ref", ref])

    completed = subprocess.run(command, check=False)
    if completed.returncode == 0:
        print(
            "Release workflow dispatched successfully for targets: "
            f"{dispatch_targets} (workflow: {workflow})."
        )
    return completed.returncode


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        targets = _parse_targets(args.targets)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2
    return _run_gh_workflow_dispatch(args.workflow, args.ref, targets)


if __name__ == "__main__":
    sys.exit(main())

