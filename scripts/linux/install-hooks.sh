#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

git config core.hooksPath .githooks
chmod +x .githooks/pre-commit .githooks/commit-msg
echo "Git hooks installed from .githooks"

