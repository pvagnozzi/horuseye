#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

he_require_command "npm" "npm is required to install GitHub Copilot CLI."

if command -v copilot >/dev/null 2>&1; then
  he_log_ok "GitHub Copilot CLI is already installed."
  exit 0
fi

he_log_info "Installing GitHub Copilot CLI..."
he_run_privileged npm install -g @github/copilot
he_log_ok "GitHub Copilot CLI installed."
