# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for logging/telemetry and TLI theming behavior."""

from edge_vision.config.schema import TelemetrySettings
from edge_vision.tli import TliController, TliStatus
from edge_vision.utils.telemetry import configure_telemetry


def test_configure_telemetry_returns_noop_when_disabled() -> None:
    telemetry = configure_telemetry(TelemetrySettings(enabled=False))
    assert telemetry.enabled is False
    with telemetry.span("noop.span"):
        assert True


def test_tli_controller_raises_on_unknown_theme() -> None:
    try:
        TliController("invalid-theme")
    except ValueError as exc:
        assert "Unknown TLI theme" in str(exc)
    else:
        raise AssertionError("Expected ValueError for unsupported theme")


def test_tli_controller_renders_without_ascii_or_emoji() -> None:
    controller = TliController(
        "professional-dark",
        enable_emoji=False,
        enable_ascii_art=False,
        show_help_footer=False,
    )
    controller.render_once(
        TliStatus(
            mode="tli",
            active_sources=["cam-0"],
            model_name="yolo11n.pt",
            local_storage="storage/local",
            remote_storage="none",
        )
    )

