# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Model catalog and model download utilities for LLM fine-tuning."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

from model_builder.types import ModelSpec

DEFAULT_MODEL_CATALOG: Final[dict[str, ModelSpec]] = {
    "tiny-gpt2": ModelSpec(key="tiny-gpt2", repository="sshleifer/tiny-gpt2"),
    "tiny-llama": ModelSpec(key="tiny-llama", repository="TinyLlama/TinyLlama-1.1B-Chat-v1.0"),
    "phi-2": ModelSpec(key="phi-2", repository="microsoft/phi-2"),
    "gemma-2b": ModelSpec(key="gemma-2b", repository="google/gemma-2b"),
}


@dataclass(slots=True)
class ModelCatalog:
    """Registry abstraction to select model references by semantic key."""

    entries: dict[str, ModelSpec]

    @classmethod
    def with_defaults(cls) -> ModelCatalog:
        """Create a mutable catalog containing built-in model presets."""

        return cls(entries=dict(DEFAULT_MODEL_CATALOG))

    def register(self, spec: ModelSpec) -> None:
        """Register or replace a model entry in the catalog."""

        self.entries[spec.key] = spec

    def choose(self, model_key: str) -> ModelSpec:
        """Resolve a model key to its full model specification."""

        if model_key not in self.entries:
            available = ", ".join(sorted(self.entries))
            raise ValueError(f"Unknown model key '{model_key}'. Available: {available}.")
        return self.entries[model_key]


class ModelDownloader:
    """Download model checkpoints from Hugging Face Hub."""

    def __init__(self, cache_dir: Path) -> None:
        self._cache_dir = cache_dir

    @property
    def cache_dir(self) -> Path:
        """Return the local cache directory used by the downloader."""

        return self._cache_dir

    def download(self, spec: ModelSpec, force: bool = False) -> Path:
        """Download a model snapshot and return the local path."""

        self._cache_dir.mkdir(parents=True, exist_ok=True)
        snapshot_download = _import_snapshot_download()
        model_path = snapshot_download(
            repo_id=spec.repository,
            revision=spec.revision,
            cache_dir=str(self._cache_dir),
            local_files_only=False,
            force_download=force,
        )
        return Path(model_path)


def _import_snapshot_download() -> Callable[..., str]:
    """Import huggingface_hub lazily to avoid hard runtime dependency."""

    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError(
            "huggingface_hub is required to download models. "
            "Install it with `uv add huggingface-hub`."
        ) from exc
    return cast(Callable[..., str], snapshot_download)
