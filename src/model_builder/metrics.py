# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Metric computation and reporting for model-builder workflows."""

from __future__ import annotations

import math
from collections import Counter
from statistics import mean
from typing import Any

from model_builder.types import MetricSnapshot, ValidationReport

Record = dict[str, Any]


class MetricsReporter:
    """Compute and render quality/training metrics in a consistent format."""

    @staticmethod
    def dataset_metrics(records: list[Record], text_field: str) -> dict[str, float]:
        """Compute high-level metrics for a text dataset."""

        if len(records) == 0:
            return {
                "records": 0.0,
                "avg_chars": 0.0,
                "min_chars": 0.0,
                "max_chars": 0.0,
                "unique_ratio": 0.0,
            }

        texts = [str(row.get(text_field, "")) for row in records]
        lengths = [len(text) for text in texts]
        unique_ratio = len(set(texts)) / len(texts)
        return {
            "records": float(len(records)),
            "avg_chars": float(mean(lengths)),
            "min_chars": float(min(lengths)),
            "max_chars": float(max(lengths)),
            "unique_ratio": unique_ratio,
        }

    @staticmethod
    def label_metrics(records: list[Record], label_field: str) -> dict[str, float]:
        """Compute label-distribution metrics when a label column exists."""

        labels = [str(row.get(label_field, "")) for row in records if label_field in row]
        if len(labels) == 0:
            return {"unique_labels": 0.0, "dominant_label_ratio": 0.0}
        counter = Counter(labels)
        dominant = counter.most_common(1)[0][1]
        return {
            "unique_labels": float(len(counter)),
            "dominant_label_ratio": dominant / len(labels),
        }

    @staticmethod
    def validation_metrics(report: ValidationReport) -> dict[str, float]:
        """Translate a validation report into scalar metrics."""

        issue_count = len(report.issues)
        issue_rate = (issue_count / report.total_records) if report.total_records > 0 else 0.0
        return {"issues": float(issue_count), "issue_rate": issue_rate}

    @staticmethod
    def training_metrics(
        self, eval_loss: float | None = None, train_loss: float | None = None
    ) -> dict[str, float]:
        """Build training metrics and derive perplexity from eval loss when available."""

        metrics: dict[str, float] = {}
        if train_loss is not None:
            metrics["train_loss"] = train_loss
        if eval_loss is not None:
            metrics["eval_loss"] = eval_loss
            metrics["perplexity"] = float(math.exp(eval_loss))
        return metrics

    def snapshots(self, metrics: dict[str, float], scope: str) -> list[MetricSnapshot]:
        """Convert scalar metrics into structured snapshot objects."""

        return [
            MetricSnapshot(name=key, value=value, metadata={"scope": scope})
            for key, value in metrics.items()
        ]

    def format_metrics(self, metrics: dict[str, float], title: str) -> str:
        """Render metrics into deterministic human-readable text."""

        lines = [f"{title}"]
        for key in sorted(metrics):
            lines.append(f"- {key}: {metrics[key]:.6f}")
        return "\n".join(lines)
