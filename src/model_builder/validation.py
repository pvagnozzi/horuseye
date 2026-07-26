# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Dataset validation checks for quality gates before fine-tuning."""

from __future__ import annotations

from typing import Any

from model_builder.types import ValidationIssue, ValidationReport

Record = dict[str, Any]


class DatasetValidator:
    """Validate schema and text constraints for LLM training records."""

    def validate(
        self,
        records: list[Record],
        text_field: str,
        required_fields: tuple[str, ...] = (),
        min_chars: int = 1,
        max_chars: int = 8_192,
    ) -> ValidationReport:
        """Validate records and return a detailed per-row issue report."""

        issues: list[ValidationIssue] = []
        invalid_rows: set[int] = set()

        for index, row in enumerate(records):
            if text_field not in row:
                issues.append(
                    ValidationIssue(index=index, reason=f"missing text field '{text_field}'")
                )
                invalid_rows.add(index)
                continue
            text = str(row[text_field])
            if len(text) < min_chars:
                issues.append(ValidationIssue(index=index, reason="text too short"))
                invalid_rows.add(index)
            if len(text) > max_chars:
                issues.append(ValidationIssue(index=index, reason="text too long"))
                invalid_rows.add(index)
            for field in required_fields:
                if field not in row:
                    issues.append(
                        ValidationIssue(index=index, reason=f"missing required field '{field}'")
                    )
                    invalid_rows.add(index)

        return ValidationReport(
            total_records=len(records),
            valid_records=len(records) - len(invalid_rows),
            issues=tuple(issues),
        )
