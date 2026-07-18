# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""OpenTelemetry runtime configuration helpers."""

from __future__ import annotations

import logging
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import Any

from edge_vision.config.schema import TelemetrySettings


@dataclass(slots=True)
class TelemetryManager:
    """Runtime telemetry facade with graceful no-op mode."""

    enabled: bool
    _tracer: Any | None = None

    def span(
        self,
        name: str,
        attributes: dict[str, str | int | float | bool] | None = None,
    ) -> AbstractContextManager[Any]:
        if not self.enabled or self._tracer is None:
            return nullcontext()
        return self._tracer.start_as_current_span(name, attributes=attributes)


def configure_telemetry(settings: TelemetrySettings) -> TelemetryManager:
    """Configure OpenTelemetry tracing according to runtime settings."""
    if not settings.enabled:
        return TelemetryManager(enabled=False)

    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError as exc:
        raise RuntimeError(
            "OpenTelemetry is enabled but dependencies are missing. "
            "Install optional dependency group 'telemetry'."
        ) from exc

    resource = Resource.create(
        {
            "service.name": settings.service_name,
            "service.version": settings.service_version,
            "deployment.environment": settings.environment,
        }
    )
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(
        endpoint=settings.otlp_endpoint,
        insecure=settings.otlp_insecure,
    )
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    tracer = trace.get_tracer(settings.service_name)
    logging.getLogger("Telemetry").info(
        "OpenTelemetry enabled (endpoint=%s, service=%s).",
        settings.otlp_endpoint,
        settings.service_name,
    )
    return TelemetryManager(enabled=True, _tracer=tracer)

