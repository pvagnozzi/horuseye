# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Configuration loading, validation, and persistence."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from edge_vision.config.schema import RootSettings


class ConfigManager:
    """Manage lifecycle operations for runtime configuration."""

    def __init__(self, config_path: Path) -> None:
        self._config_path = config_path

    @property
    def config_path(self) -> Path:
        return self._config_path

    def exists(self) -> bool:
        return self._config_path.exists()

    def load(self) -> RootSettings:
        with self._config_path.open("rb") as file_obj:
            raw_data = tomllib.load(file_obj)
        return RootSettings.from_dict(raw_data)

    def save(self, settings: RootSettings) -> None:
        self._config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = self._to_builtin_types(settings.to_dict())
        toml_text = self._to_toml(payload)
        self._config_path.write_text(toml_text, encoding="utf-8")

    def write_with_updates(self, settings: RootSettings, updates: dict[str, Any]) -> RootSettings:
        merged = settings.apply_overrides(updates)
        self.save(merged)
        return merged

    def _to_builtin_types(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {k: self._to_builtin_types(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self._to_builtin_types(v) for v in value]
        if isinstance(value, Path):
            return str(value)
        return value

    def _to_toml(self, payload: dict[str, Any]) -> str:
        lines: list[str] = []
        self._serialize_table(lines, [], payload)
        return "\n".join(lines) + "\n"

    def _serialize_table(self, lines: list[str], prefix: list[str], table: dict[str, Any]) -> None:
        for key, value in table.items():
            if isinstance(value, dict):
                section = prefix + [key]
                lines.append(f"[{'.'.join(section)}]")
                self._serialize_table(lines, section, value)
            else:
                lines.append(f"{key} = {self._format_value(value)}")
        lines.append("")

    def _format_value(self, value: Any) -> str:
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (int, float)):
            return str(value)
        if isinstance(value, list):
            joined = ", ".join(self._format_value(v) for v in value)
            return f"[{joined}]"
        escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
