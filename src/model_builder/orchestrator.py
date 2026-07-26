# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""End-to-end orchestration for reusable LLM fine-tuning MLOps workflows."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from model_builder.data import DatasetDownloader, DatasetProcessor
from model_builder.metrics import MetricsReporter
from model_builder.modeling import ModelCatalog, ModelDownloader
from model_builder.testing import MLOpsSmokeTester
from model_builder.training import LLMFineTuner
from model_builder.types import DatasetSpec, NormalizationConfig, TrainingSpec
from model_builder.validation import DatasetValidator

Record = dict[str, Any]


class MLOpsOrchestrator:
    """Composable orchestrator to run the full data-to-training workflow."""

    def __init__(
        self,
        model_catalog: ModelCatalog,
        model_downloader: ModelDownloader,
        dataset_downloader: DatasetDownloader,
        dataset_processor: DatasetProcessor,
        dataset_validator: DatasetValidator,
        fine_tuner: LLMFineTuner,
        metrics_reporter: MetricsReporter,
        smoke_tester: MLOpsSmokeTester,
    ) -> None:
        """Create an orchestrator from composable services."""

        self._model_catalog = model_catalog
        self._model_downloader = model_downloader
        self._dataset_downloader = dataset_downloader
        self._dataset_processor = dataset_processor
        self._dataset_validator = dataset_validator
        self._fine_tuner = fine_tuner
        self._metrics_reporter = metrics_reporter
        self._smoke_tester = smoke_tester

    @classmethod
    def from_paths(cls, model_cache_dir: Path, dataset_cache_dir: Path) -> MLOpsOrchestrator:
        """Build a default orchestrator wired with built-in implementations."""

        return cls(
            model_catalog=ModelCatalog.with_defaults(),
            model_downloader=ModelDownloader(cache_dir=model_cache_dir),
            dataset_downloader=DatasetDownloader(cache_dir=dataset_cache_dir),
            dataset_processor=DatasetProcessor(),
            dataset_validator=DatasetValidator(),
            fine_tuner=LLMFineTuner(),
            metrics_reporter=MetricsReporter(),
            smoke_tester=MLOpsSmokeTester(),
        )

    def choose_model(self, model_key: str) -> str:
        """Select a model repository from catalog key."""

        return self._model_catalog.choose(model_key).repository

    def download_model(self, model_key: str, force: bool = False) -> Path:
        """Download a model checkpoint using a catalog key."""

        model_spec = self._model_catalog.choose(model_key)
        return self._model_downloader.download(model_spec, force=force)

    def download_dataset(self, spec: DatasetSpec, limit: int | None = None) -> list[Record]:
        """Download a dataset split into memory."""

        return self._dataset_downloader.download(spec, limit=limit)

    def normalize_dataset(
        self,
        records: list[Record],
        text_field: str,
        config: NormalizationConfig | None = None,
    ) -> list[Record]:
        """Normalize and clean input records."""

        return self._dataset_processor.normalize(records, text_field=text_field, config=config)

    def verify_dataset(self, records: list[Record], text_field: str) -> tuple[bool, str]:
        """Validate dataset and return pass/fail and formatted metrics text."""

        report = self._dataset_validator.validate(records, text_field=text_field)
        metrics = self._metrics_reporter.validation_metrics(report)
        text = self._metrics_reporter.format_metrics(metrics, title="Validation Metrics")
        return report.is_valid, text

    def print_dataset_metrics(self, records: list[Record], text_field: str) -> str:
        """Render dataset quality metrics."""

        metrics = self._metrics_reporter.dataset_metrics(records, text_field=text_field)
        return self._metrics_reporter.format_metrics(metrics, title="Dataset Metrics")

    def run_smoke_tests(self, records: list[Record], text_field: str) -> tuple[bool, str]:
        """Execute basic smoke tests and return summary output."""

        results = self._smoke_tester.run_all(records=records, text_field=text_field)
        success = all(result.success for result in results)
        lines = ["Smoke Tests"]
        for result in results:
            state = "PASS" if result.success else "FAIL"
            lines.append(f"- {result.name}: {state} ({result.details})")
        return success, "\n".join(lines)

    def fine_tune(
        self,
        model_path: str | Path,
        records: list[Record],
        text_field: str,
        spec: TrainingSpec,
    ) -> tuple[dict[str, float], str]:
        """Run deterministic train/eval split and execute fine-tuning."""

        train_records, eval_records = self._dataset_processor.train_test_split(
            records, spec.test_ratio, seed=spec.seed
        )
        metrics = self._fine_tuner.fine_tune(
            model_ref=model_path,
            train_records=train_records,
            eval_records=eval_records,
            text_field=text_field,
            spec=spec,
        )
        rendered = self._metrics_reporter.format_metrics(
            self._metrics_reporter.training_metrics(
                train_loss=metrics.get("train_loss"),
                eval_loss=metrics.get("eval_loss"),
            ),
            title="Training Metrics",
        )
        return metrics, rendered


def create_mlops_orchestrator(model_cache_dir: Path, dataset_cache_dir: Path) -> MLOpsOrchestrator:
    """Factory helper that returns a default orchestrator instance."""

    return MLOpsOrchestrator.from_paths(
        model_cache_dir=model_cache_dir,
        dataset_cache_dir=dataset_cache_dir,
    )
