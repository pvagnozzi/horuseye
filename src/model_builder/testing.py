# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Lightweight MLOps smoke tests for fast local sanity checks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

Record = dict[str, Any]


@dataclass(slots=True, frozen=True)
class SmokeTestResult:
    """Simple result for smoke-test execution."""

    name: str
    success: bool
    details: str


class MLOpsSmokeTester:
    """Execute portable and dependency-light checks on the data pipeline."""

    def run_all(self, records: list[Record], text_field: str) -> tuple[SmokeTestResult, ...]:
        """Run all smoke checks and return individual results."""

        checks = (
            self._test_non_empty(records),
            self._test_text_contract(records, text_field),
            self._test_duplicates(records, text_field),
        )
        return checks

    def _test_non_empty(self, records: list[Record]) -> SmokeTestResult:
        """Ensure dataset contains at least one record."""

        success = len(records) > 0
        return SmokeTestResult(
            name="dataset-not-empty",
            success=success,
            details=f"records={len(records)}",
        )

    def _test_text_contract(self, records: list[Record], text_field: str) -> SmokeTestResult:
        """Ensure every record contains the expected text field."""

        missing = sum(1 for row in records if text_field not in row)
        success = missing == 0
        return SmokeTestResult(
            name="text-field-contract",
            success=success,
            details=f"missing={missing}",
        )

    def _test_duplicates(self, records: list[Record], text_field: str) -> SmokeTestResult:
        """Detect duplicate text samples to avoid data leakage."""

        values = [str(row.get(text_field, "")) for row in records if text_field in row]
        duplicate_count = len(values) - len(set(values))
        success = duplicate_count == 0
        return SmokeTestResult(
            name="text-duplicates",
            success=success,
            details=f"duplicates={duplicate_count}",
        )
