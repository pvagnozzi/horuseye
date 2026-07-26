#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v devcontainer >/dev/null 2>&1; then
  he_log_ok "devcontainer CLI is already installed."
  exit 0
fi

he_require_command "npm" "npm is required to install devcontainer CLI."

he_log_info "Installing devcontainer CLI..."
he_run_privileged npm install -g @devcontainers/cli
he_log_ok "devcontainer CLI installed."
