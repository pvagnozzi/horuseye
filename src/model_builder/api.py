# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""High-level utility functions for model-builder MLOps workflows."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from model_builder.orchestrator import MLOpsOrchestrator
from model_builder.types import DatasetSpec, NormalizationConfig, TrainingSpec

Record = dict[str, Any]


def load_local_dataset(dataset_path: Path) -> list[Record]:
    """Load a local JSONL dataset file into in-memory records."""

    from model_builder.data import DatasetDownloader

    return DatasetDownloader.load_jsonl(dataset_path)


def choose_model(orchestrator: MLOpsOrchestrator, model_key: str) -> str:
    """Choose a model repository from a semantic model key."""

    return orchestrator.choose_model(model_key)


def download_model(orchestrator: MLOpsOrchestrator, model_key: str, force: bool = False) -> Path:
    """Download a model by key and return local path."""

    return orchestrator.download_model(model_key=model_key, force=force)


def download_dataset(
    orchestrator: MLOpsOrchestrator,
    dataset_id: str,
    split: str = "train",
    subset: str | None = None,
    text_field: str = "text",
    limit: int | None = None,
) -> list[Record]:
    """Download a dataset split by id and optional subset."""

    spec = DatasetSpec(
        dataset_id=dataset_id,
        split=split,
        subset=subset,
        text_field=text_field,
    )
    return orchestrator.download_dataset(spec=spec, limit=limit)


def normalize_dataset(
    orchestrator: MLOpsOrchestrator,
    records: list[Record],
    text_field: str,
    config: NormalizationConfig | None = None,
) -> list[Record]:
    """Normalize and clean dataset records."""

    return orchestrator.normalize_dataset(records=records, text_field=text_field, config=config)


def verify_dataset(
    orchestrator: MLOpsOrchestrator, records: list[Record], text_field: str
) -> tuple[bool, str]:
    """Run schema/content verification and return validation output."""

    return orchestrator.verify_dataset(records=records, text_field=text_field)


def print_dataset_metrics(
    orchestrator: MLOpsOrchestrator, records: list[Record], text_field: str
) -> str:
    """Return formatted dataset metrics."""

    return orchestrator.print_dataset_metrics(records=records, text_field=text_field)


def run_smoke_tests(
    orchestrator: MLOpsOrchestrator, records: list[Record], text_field: str
) -> tuple[bool, str]:
    """Run smoke checks on normalized data."""

    return orchestrator.run_smoke_tests(records=records, text_field=text_field)


def fine_tune_model(
    orchestrator: MLOpsOrchestrator,
    model_path: str | Path,
    records: list[Record],
    text_field: str,
    spec: TrainingSpec,
) -> tuple[dict[str, float], str]:
    """Fine-tune a model and return metrics + formatted summary."""

    return orchestrator.fine_tune(
        model_path=model_path, records=records, text_field=text_field, spec=spec
    )
