# Model Builder MLOps (LLM Fine-Tuning)

## Overview

`model_builder` provides a modular MLOps workflow for LLM fine-tuning:

1. Choose and download a model (`ModelCatalog`, `ModelDownloader`)
2. Download or load datasets (`DatasetDownloader`)
3. Normalize and clean data (`DatasetProcessor`)
4. Validate records (`DatasetValidator`)
5. Print metrics (`MetricsReporter`)
6. Run smoke tests (`MLOpsSmokeTester`)
7. Fine-tune model (`LLMFineTuner`)
8. Orchestrate end-to-end flow (`MLOpsOrchestrator`)

## Optional dependencies

Install MLOps dependencies before training:

```bash
uv add datasets transformers huggingface-hub accelerate torch
```

## Tiny LLM + sample dataset example

This repository includes:

- Tiny model key: `tiny-gpt2` (`sshleifer/tiny-gpt2`)
- Sample dataset: `tests/fixtures/model_builder/sample_llm_dataset.jsonl`
- End-to-end script: `scripts/python/model_builder_example.py`

### Run preprocessing and validations only

```bash
uv run python scripts/python/model_builder_example.py
```

### Run full fine-tuning

```bash
uv run python scripts/python/model_builder_example.py --run-training
```

## High-level API quick start

```python
from pathlib import Path

from model_builder import (
    NormalizationConfig,
    TrainingSpec,
    create_mlops_orchestrator,
    download_model,
    normalize_dataset,
    print_dataset_metrics,
    run_smoke_tests,
    verify_dataset,
)
from model_builder.data import DatasetDownloader

orchestrator = create_mlops_orchestrator(
    model_cache_dir=Path("models/mlops-cache"),
    dataset_cache_dir=Path("storage/mlops-cache"),
)
records = DatasetDownloader.load_jsonl(Path("tests/fixtures/model_builder/sample_llm_dataset.jsonl"))
normalized = normalize_dataset(orchestrator, records, "text", NormalizationConfig())
print(print_dataset_metrics(orchestrator, normalized, "text"))
print(verify_dataset(orchestrator, normalized, "text")[1])
print(run_smoke_tests(orchestrator, normalized, "text")[1])

model_path = download_model(orchestrator, "tiny-gpt2")
metrics, report = orchestrator.fine_tune(
    model_path=model_path,
    records=normalized,
    text_field="text",
    spec=TrainingSpec(output_dir=Path("storage/mlops-runs/tiny-gpt2")),
)
print(metrics)
print(report)
```
