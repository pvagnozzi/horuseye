# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Dataset download, cleaning, normalization, and export helpers."""

from __future__ import annotations

import json
import random
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

from model_builder.types import DatasetSpec, NormalizationConfig

Record = dict[str, Any]


class DatasetDownloader:
    """Download datasets from Hugging Face and convert rows to python dictionaries."""

    def __init__(self, cache_dir: Path) -> None:
        self._cache_dir = cache_dir

    def download(self, spec: DatasetSpec, limit: int | None = None) -> list[Record]:
        """Download a split from Hugging Face and return materialized row dictionaries."""

        load_dataset = _import_load_dataset()
        dataset = load_dataset(
            path=spec.dataset_id,
            name=spec.subset,
            split=spec.split,
            cache_dir=str(self._cache_dir),
        )
        if limit is not None:
            if limit <= 0:
                raise ValueError("limit must be greater than 0 when provided.")
            dataset = dataset.select(range(min(limit, len(dataset))))
        return [dict(item) for item in dataset]

    @staticmethod
    def save_jsonl(records: list[Record], output_path: Path) -> None:
        """Persist records into UTF-8 JSONL format."""

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file_obj:
            for row in records:
                file_obj.write(json.dumps(row, ensure_ascii=False) + "\n")

    @staticmethod
    def load_jsonl(input_path: Path) -> list[Record]:
        """Load UTF-8 JSONL records from local disk."""

        records: list[Record] = []
        with input_path.open("r", encoding="utf-8") as file_obj:
            for line_number, line in enumerate(file_obj, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    payload = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON at line {line_number} in '{input_path}'."
                    ) from exc
                if not isinstance(payload, dict):
                    raise ValueError(
                        f"Line {line_number} in '{input_path}' must contain a JSON object."
                    )
                records.append(cast(Record, payload))
        return records


class DatasetProcessor:
    """Normalize and clean dataset records for stable fine-tuning inputs."""

    _spaces_pattern = re.compile(r"\s+")

    def normalize(
        self,
        records: list[Record],
        text_field: str,
        config: NormalizationConfig | None = None,
    ) -> list[Record]:
        """Normalize and filter records according to the selected config."""

        selected = config or NormalizationConfig()
        normalized: list[Record] = []
        seen_texts: set[str] = set()

        for row in records:
            if text_field not in row:
                continue
            raw_text = str(row[text_field])
            text = self._normalize_text(raw_text, selected)
            if not self._is_valid_text(text, selected):
                continue
            if selected.deduplicate:
                if text in seen_texts:
                    continue
                seen_texts.add(text)
            updated = dict(row)
            updated[text_field] = text
            normalized.append(updated)
        return normalized

    def train_test_split(
        self,
        records: list[Record],
        test_ratio: float,
        seed: int = 42,
    ) -> tuple[list[Record], list[Record]]:
        """Create a deterministic randomized train/eval split with at least one eval record."""

        if len(records) < 2:
            raise ValueError("At least two records are required to create train and eval splits.")
        if not 0.0 < test_ratio < 1.0:
            raise ValueError("test_ratio must be between 0 and 1.")
        eval_count = max(1, min(len(records) - 1, int(round(len(records) * test_ratio))))
        shuffled = list(records)
        random.Random(seed).shuffle(shuffled)
        split_index = len(shuffled) - eval_count
        return shuffled[:split_index], shuffled[split_index:]

    def _normalize_text(self, text: str, config: NormalizationConfig) -> str:
        """Normalize one text sample based on whitespace and case rules."""

        normalized = text
        if config.trim_whitespace:
            normalized = normalized.strip()
        if config.collapse_spaces:
            normalized = self._spaces_pattern.sub(" ", normalized)
        if config.lowercase:
            normalized = normalized.lower()
        return normalized

    def _is_valid_text(self, text: str, config: NormalizationConfig) -> bool:
        """Check normalized text against configured constraints."""

        if not text and config.remove_empty_records:
            return False
        length = len(text)
        return config.min_chars <= length <= config.max_chars


def _import_load_dataset() -> Callable[..., Any]:
    """Import datasets loader lazily to keep core package lightweight."""

    try:
        from datasets import load_dataset
    except ImportError as exc:
        raise RuntimeError(
            "datasets is required to download datasets. Install it with `uv add datasets`."
        ) from exc
    return cast(Callable[..., Any], load_dataset)
