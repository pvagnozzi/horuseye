#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

if [[ ! -f ".venv/bin/activate" ]]; then
  echo "Virtual environment not found. Run scripts/macos/create-venv.sh first." >&2
  exit 1
fi

# shellcheck source=/dev/null
source .venv/bin/activate
echo "Virtual environment activated."
