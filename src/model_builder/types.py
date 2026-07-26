# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Shared contracts for LLM MLOps workflows."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True, frozen=True)
class ModelSpec:
    """Descriptor for a model reference in a remote model registry."""

    key: str  # Semantic key used by the local model catalog.
    repository: str  # Hugging Face repository id.
    revision: str = "main"  # Branch, tag, or commit sha.


@dataclass(slots=True, frozen=True)
class DatasetSpec:
    """Descriptor for a dataset in Hugging Face datasets hub."""

    dataset_id: str  # Hugging Face dataset id.
    split: str = "train"  # Split to load (train/validation/test/custom).
    subset: str | None = None  # Optional subset/configuration name.
    text_field: str = "text"  # Column name containing raw training text.


@dataclass(slots=True, frozen=True)
class NormalizationConfig:
    """Text normalization and filtering configuration."""

    lowercase: bool = False  # Normalize all text to lowercase.
    trim_whitespace: bool = True  # Strip leading/trailing whitespace.
    collapse_spaces: bool = True  # Collapse repeated whitespace into one space.
    remove_empty_records: bool = True  # Drop empty strings after normalization.
    min_chars: int = 1  # Minimum accepted text length.
    max_chars: int = 8_192  # Maximum accepted text length.
    deduplicate: bool = True  # Remove duplicate text samples.


@dataclass(slots=True, frozen=True)
class TrainingSpec:
    """Training configuration for transformer fine-tuning."""

    output_dir: Path  # Output directory for checkpoints, tokenizer, and logs.
    num_train_epochs: int = 1  # Number of full passes over training data.
    per_device_train_batch_size: int = 2  # Training batch size per device.
    per_device_eval_batch_size: int = 2  # Evaluation batch size per device.
    learning_rate: float = 5e-5  # Optimizer learning rate.
    warmup_steps: int = 0  # Warmup scheduler steps.
    weight_decay: float = 0.01  # Optimizer weight decay coefficient.
    logging_steps: int = 10  # Step interval for training logs.
    save_steps: int = 100  # Step interval for saving checkpoints.
    eval_steps: int = 100  # Step interval for evaluation.
    max_length: int = 512  # Maximum token length for truncation.
    test_ratio: float = 0.1  # Fraction of records allocated to evaluation.
    seed: int = 42  # Seed for deterministic shuffling/splitting.


@dataclass(slots=True, frozen=True)
class ValidationIssue:
    """Single validation issue found while checking a dataset."""

    index: int  # Original row index in the checked dataset.
    reason: str  # Human-readable reason for the validation failure.


@dataclass(slots=True, frozen=True)
class ValidationReport:
    """Validation output for processed records."""

    total_records: int  # Total inspected rows.
    valid_records: int  # Number of rows without validation errors.
    issues: tuple[ValidationIssue, ...] = field(default_factory=tuple)  # Collected issues.

    @property
    def is_valid(self) -> bool:
        """Return True when at least one row exists and no issues were found."""

        return self.total_records > 0 and len(self.issues) == 0


@dataclass(slots=True, frozen=True)
class MetricSnapshot:
    """Structured metric payload for logs and reporting."""

    name: str  # Metric name.
    value: float  # Metric numeric value.
    metadata: dict[str, Any] = field(default_factory=dict)  # Extra contextual dimensions.
