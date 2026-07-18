# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for CLI parser and runtime overrides."""

from pathlib import Path

from edge_vision.cli import build_parser, overrides_from_args


def test_build_parser_defaults() -> None:
    parser = build_parser()
    args = parser.parse_args([])

    assert args.config == Path("config/settings.toml")
    assert args.mode is None
    assert args.yolo_model is None
    assert args.poll_interval is None
    assert args.probe is False


def test_overrides_from_args_builds_nested_payload() -> None:
    parser = build_parser()
    args = parser.parse_args(
        ["--mode", "cli", "--yolo-model", "custom.pt", "--poll-interval", "0.25"]
    )

    updates = overrides_from_args(args)
    assert updates == {
        "app": {"mode": "cli", "poll_interval_seconds": 0.25},
        "yolo": {"model_name": "custom.pt"},
    }

