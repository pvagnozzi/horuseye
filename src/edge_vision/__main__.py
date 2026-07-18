# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Program entrypoint for edge vision platform."""

from __future__ import annotations

import logging
from pathlib import Path

from edge_vision.app import AppOrchestrator
from edge_vision.camera.probe import CameraProbeService
from edge_vision.cli import build_parser, overrides_from_args
from edge_vision.config.manager import ConfigManager
from edge_vision.config.schema import RootSettings


def _bootstrap_default_config(config_manager: ConfigManager) -> RootSettings:
    settings = RootSettings()
    if not config_manager.exists():
        probe = CameraProbeService()
        sources = probe.probe(
            max_usb_index=settings.camera.probe_max_usb_index,
            enable_picam=settings.camera.enable_picam,
        )
        settings.camera.sources = [source.source_ref for source in sources]
        config_manager.save(settings)
        return settings
    return config_manager.load()


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    config_path = Path(args.config)
    config_manager = ConfigManager(config_path)
    settings = _bootstrap_default_config(config_manager)

    updates = overrides_from_args(args)
    if updates:
        settings = settings.apply_overrides(updates)
        config_manager.save(settings)

    if (
        not args.probe
        and args.mode is None
        and args.yolo_model is None
        and args.poll_interval is None
    ):
        settings.app.mode = "tli"

    try:
        orchestrator = AppOrchestrator(
            config_manager=config_manager,
            settings=settings,
            force_probe=args.probe,
        )
        orchestrator.run()
    except KeyboardInterrupt:
        logging.getLogger("edge_vision.__main__").info("Interrupted by user.")
    except (RuntimeError, ValueError, OSError):
        logger = logging.getLogger("edge_vision.__main__")
        logger.exception("Application terminated due to runtime error.")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
