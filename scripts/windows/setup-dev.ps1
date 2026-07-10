# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

uv --version
uv sync --extra dev
uv run python -V
Write-Host "Development environment is ready."
