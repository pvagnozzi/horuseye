# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Logging utility helpers."""

from __future__ import annotations

import logging


def configure_logging(
    level: str = "INFO",
    *,
    detailed: bool = True,
    service_name: str = "horuseye",
) -> None:
    """Configure root logger with structured detailed format."""
    base_format = (
        "%(asctime)s | %(levelname)-8s | %(name)s | service=%(service)s "
        "| %(message)s"
    )
    detailed_format = (
        "%(asctime)s | %(levelname)-8s | %(name)s | service=%(service)s "
        "| thread=%(threadName)s | module=%(module)s:%(lineno)d | %(message)s"
    )

    old_factory = logging.getLogRecordFactory()

    def _record_factory(*args: object, **kwargs: object) -> logging.LogRecord:
        record = old_factory(*args, **kwargs)
        record.service = service_name
        return record

    logging.setLogRecordFactory(_record_factory)
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format=detailed_format if detailed else base_format,
        force=True,
    )
