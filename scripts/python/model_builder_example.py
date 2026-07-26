# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Complete model_builder example with tiny LLM and sample dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

from model_builder.data import DatasetDownloader
from model_builder.orchestrator import create_mlops_orchestrator
from model_builder.types import NormalizationConfig, TrainingSpec


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for the end-to-end MLOps example."""

    parser = argparse.ArgumentParser(description="Run model_builder MLOps example.")
    parser.add_argument(
        "--dataset-path",
        type=Path,
        default=Path("tests/fixtures/model_builder/sample_llm_dataset.jsonl"),
        help="Local JSONL dataset path.",
    )
    parser.add_argument(
        "--model-key",
        default="tiny-gpt2",
        help="Model catalog key to download and fine-tune.",
    )
    parser.add_argument(
        "--run-training",
        action="store_true",
        help="Execute fine-tuning step (requires transformers/datasets/huggingface-hub).",
    )
    return parser.parse_args()


def main() -> None:
    """Run preprocessing, validation, metrics, and optional fine-tuning."""

    args = parse_args()
    repo_root = Path(__file__).resolve().parents[2]
    orchestrator = create_mlops_orchestrator(
        model_cache_dir=repo_root / "models" / "mlops-cache",
        dataset_cache_dir=repo_root / "storage" / "mlops-cache",
    )

    dataset_path = args.dataset_path
    if not dataset_path.is_absolute():
        dataset_path = repo_root / dataset_path
    records = DatasetDownloader.load_jsonl(dataset_path)

    normalized = orchestrator.normalize_dataset(
        records=records,
        text_field="text",
        config=NormalizationConfig(
            lowercase=False,
            trim_whitespace=True,
            collapse_spaces=True,
            remove_empty_records=True,
            min_chars=16,
            max_chars=2_048,
            deduplicate=True,
        ),
    )
    print(orchestrator.print_dataset_metrics(normalized, text_field="text"))

    is_valid, validation_text = orchestrator.verify_dataset(normalized, text_field="text")
    print(validation_text)
    if not is_valid:
        raise RuntimeError("Dataset validation failed.")

    smoke_ok, smoke_text = orchestrator.run_smoke_tests(normalized, text_field="text")
    print(smoke_text)
    if not smoke_ok:
        raise RuntimeError("Smoke tests failed.")

    if not args.run_training:
        print("Training skipped. Re-run with --run-training to execute tiny LLM fine-tuning.")
        return

    model_path = orchestrator.download_model(args.model_key)
    _, training_text = orchestrator.fine_tune(
        model_path=model_path,
        records=normalized,
        text_field="text",
        spec=TrainingSpec(
            output_dir=repo_root / "storage" / "mlops-runs" / "tiny-gpt2-example",
            num_train_epochs=1,
            per_device_train_batch_size=1,
            per_device_eval_batch_size=1,
            learning_rate=5e-5,
            warmup_steps=0,
            weight_decay=0.01,
            logging_steps=1,
            save_steps=5,
            eval_steps=5,
            max_length=128,
            test_ratio=0.2,
            seed=42,
        ),
    )
    print(training_text)


if __name__ == "__main__":
    main()
