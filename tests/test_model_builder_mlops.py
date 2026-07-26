# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Tests for model_builder MLOps components."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from model_builder.data import DatasetDownloader, DatasetProcessor
from model_builder.metrics import MetricsReporter
from model_builder.modeling import ModelCatalog, ModelDownloader
from model_builder.orchestrator import MLOpsOrchestrator
from model_builder.testing import MLOpsSmokeTester
from model_builder.training import LLMFineTuner
from model_builder.types import DatasetSpec, ModelSpec, NormalizationConfig, TrainingSpec
from model_builder.validation import DatasetValidator

Record = dict[str, Any]


def test_model_catalog_choose_and_register() -> None:
    catalog = ModelCatalog.with_defaults()
    custom = ModelSpec(key="custom", repository="org/custom-llm")
    catalog.register(custom)

    selected = catalog.choose("custom")
    assert selected.repository == "org/custom-llm"


def test_dataset_processor_normalize_and_split() -> None:
    processor = DatasetProcessor()
    records: list[Record] = [
        {"text": "  Hello   world  "},
        {"text": "hello world"},
        {"text": ""},
        {"x": "missing"},
    ]
    normalized = processor.normalize(
        records=records,
        text_field="text",
        config=NormalizationConfig(lowercase=True, deduplicate=True),
    )

    assert normalized == [{"text": "hello world"}]
    train_records, eval_records = processor.train_test_split(
        normalized * 3,
        test_ratio=0.34,
        seed=7,
    )
    assert len(train_records) == 2
    assert len(eval_records) == 1


def test_dataset_validator_detects_contract_issues() -> None:
    validator = DatasetValidator()
    records: list[Record] = [{"text": "ok", "label": "a"}, {"label": "b"}, {"text": ""}]

    report = validator.validate(
        records=records,
        text_field="text",
        required_fields=("label",),
        min_chars=1,
    )

    assert report.total_records == 3
    assert not report.is_valid
    assert len(report.issues) == 3
    assert report.valid_records == 1


class _FakeModelDownloader(ModelDownloader):
    def download(self, spec: ModelSpec, force: bool = False) -> Path:
        suffix = "force" if force else "normal"
        return Path(f"C:/tmp/{spec.key}-{suffix}")


class _FakeDatasetDownloader(DatasetDownloader):
    def download(self, spec: DatasetSpec, limit: int | None = None) -> list[Record]:
        rows = [{"text": "a"}, {"text": "b"}, {"text": "c"}, {"text": "d"}]
        return rows if limit is None else rows[:limit]


class _FakeFineTuner(LLMFineTuner):
    def fine_tune(
        self,
        model_ref: str | Path,
        train_records: list[Record],
        eval_records: list[Record],
        text_field: str,
        spec: TrainingSpec,
    ) -> dict[str, float]:
        _ = (model_ref, train_records, eval_records, text_field, spec)
        return {"train_loss": 1.2, "eval_loss": 1.0}


def test_orchestrator_end_to_end_with_fakes(tmp_path: Path) -> None:
    catalog = ModelCatalog(entries={"tiny": ModelSpec(key="tiny", repository="org/tiny-llm")})
    orchestrator = MLOpsOrchestrator(
        model_catalog=catalog,
        model_downloader=_FakeModelDownloader(cache_dir=tmp_path / "models"),
        dataset_downloader=_FakeDatasetDownloader(cache_dir=tmp_path / "datasets"),
        dataset_processor=DatasetProcessor(),
        dataset_validator=DatasetValidator(),
        fine_tuner=_FakeFineTuner(),
        metrics_reporter=MetricsReporter(),
        smoke_tester=MLOpsSmokeTester(),
    )

    assert orchestrator.choose_model("tiny") == "org/tiny-llm"
    model_path = orchestrator.download_model("tiny", force=True)
    assert str(model_path).endswith("tiny-force")

    downloaded = orchestrator.download_dataset(
        DatasetSpec(dataset_id="any", split="train", text_field="text"),
        limit=3,
    )
    normalized = orchestrator.normalize_dataset(downloaded, text_field="text")
    valid, validation_text = orchestrator.verify_dataset(normalized, text_field="text")
    smoke_ok, smoke_text = orchestrator.run_smoke_tests(normalized, text_field="text")
    _, training_text = orchestrator.fine_tune(
        model_path=model_path,
        records=normalized,
        text_field="text",
        spec=TrainingSpec(output_dir=Path("C:/tmp/unused"), test_ratio=0.34),
    )

    assert valid
    assert smoke_ok
    assert "Validation Metrics" in validation_text
    assert "Smoke Tests" in smoke_text
    assert "Training Metrics" in training_text


def test_dataset_downloader_load_jsonl(tmp_path: Path) -> None:
    file_path = tmp_path / "dataset.jsonl"
    rows = [{"text": "first"}, {"text": "second", "label": "ok"}]
    with file_path.open("w", encoding="utf-8") as file_obj:
        for row in rows:
            file_obj.write(json.dumps(row) + "\n")

    loaded = DatasetDownloader.load_jsonl(file_path)
    assert loaded == rows
