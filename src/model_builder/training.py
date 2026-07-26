# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""LLM fine-tuning implementation based on Hugging Face transformers."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

from model_builder.types import TrainingSpec

Record = dict[str, Any]


class LLMFineTuner:
    """Fine-tune causal language models from preprocessed records."""

    def fine_tune(
        self,
        model_ref: str | Path,
        train_records: list[Record],
        eval_records: list[Record],
        text_field: str,
        spec: TrainingSpec,
    ) -> dict[str, float]:
        """Run fine-tuning and return train/eval loss metrics."""

        if len(train_records) == 0:
            raise ValueError("train_records cannot be empty.")
        if len(eval_records) == 0:
            raise ValueError("eval_records cannot be empty.")

        transformers = _import_transformers()
        datasets = _import_datasets()

        tokenizer = transformers.AutoTokenizer.from_pretrained(str(model_ref))
        model = transformers.AutoModelForCausalLM.from_pretrained(str(model_ref))
        if tokenizer.pad_token is None:
            if tokenizer.eos_token is None:
                raise ValueError(
                    "Tokenizer must expose eos_token or pad_token for language modeling."
                )
            tokenizer.pad_token = tokenizer.eos_token

        train_dataset = datasets.Dataset.from_list(train_records)
        eval_dataset = datasets.Dataset.from_list(eval_records)

        def tokenize(batch: dict[str, list[str]]) -> dict[str, Any]:
            return cast(
                dict[str, Any],
                tokenizer(
                    batch[text_field],
                    truncation=True,
                    padding=False,
                    max_length=spec.max_length,
                ),
            )

        train_tokenized = train_dataset.map(tokenize, batched=True)
        eval_tokenized = eval_dataset.map(tokenize, batched=True)

        spec.output_dir.mkdir(parents=True, exist_ok=True)
        training_args = transformers.TrainingArguments(
            output_dir=str(spec.output_dir),
            num_train_epochs=spec.num_train_epochs,
            per_device_train_batch_size=spec.per_device_train_batch_size,
            per_device_eval_batch_size=spec.per_device_eval_batch_size,
            learning_rate=spec.learning_rate,
            warmup_steps=spec.warmup_steps,
            weight_decay=spec.weight_decay,
            logging_steps=spec.logging_steps,
            save_steps=spec.save_steps,
            eval_steps=spec.eval_steps,
            evaluation_strategy="steps",
            save_strategy="steps",
            seed=spec.seed,
            report_to=[],
        )
        collator = transformers.DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

        trainer = transformers.Trainer(
            model=model,
            args=training_args,
            train_dataset=train_tokenized,
            eval_dataset=eval_tokenized,
            data_collator=collator,
        )
        train_output = trainer.train()
        eval_output = trainer.evaluate()
        trainer.save_model(str(spec.output_dir / "model"))
        tokenizer.save_pretrained(str(spec.output_dir / "tokenizer"))

        metrics: dict[str, float] = {}
        if "train_loss" in train_output.metrics:
            metrics["train_loss"] = float(train_output.metrics["train_loss"])
        if "eval_loss" in eval_output:
            metrics["eval_loss"] = float(eval_output["eval_loss"])
        return metrics


def _import_transformers() -> Any:
    """Import transformers lazily to keep startup light when training is unused."""

    try:
        import transformers
    except ImportError as exc:
        raise RuntimeError(
            "transformers is required for fine-tuning. Install it with `uv add transformers`."
        ) from exc
    return transformers


def _import_datasets() -> Any:
    """Import datasets lazily to keep startup light when training is unused."""

    try:
        import datasets
    except ImportError as exc:
        raise RuntimeError(
            "datasets is required for fine-tuning. Install it with `uv add datasets`."
        ) from exc
    return datasets
