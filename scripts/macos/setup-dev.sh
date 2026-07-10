#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

uv --version
uv sync --extra dev
uv run python -V
echo "Development environment is ready."
