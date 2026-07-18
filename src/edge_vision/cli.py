# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""CLI argument parsing and runtime overrides."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any


def build_parser() -> argparse.ArgumentParser:
    """Create CLI parser for edge vision runtime."""
    parser = argparse.ArgumentParser(prog="horuseye", description="HorusEye edge vision pipeline")
    parser.add_argument("--config", type=Path, default=Path("config/settings.toml"))
    parser.add_argument("--mode", choices=["cli", "tli"], default=None)
    parser.add_argument(
        "--yolo-model",
        default=None,
        help="Override YOLO model name, example yolo11n.pt",
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        default=None,
        help="Polling interval in seconds",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help="Run camera probing and persist discovered sources",
    )
    return parser


def overrides_from_args(args: argparse.Namespace) -> dict[str, Any]:
    """Build nested update payload from CLI arguments."""
    updates: dict[str, Any] = {}
    if args.mode is not None:
        updates.setdefault("app", {})["mode"] = args.mode
    if args.yolo_model is not None:
        updates.setdefault("yolo", {})["model_name"] = args.yolo_model
    if args.poll_interval is not None:
        updates.setdefault("app", {})["poll_interval_seconds"] = args.poll_interval
    return updates
