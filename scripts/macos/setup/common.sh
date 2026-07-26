#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"

macos_require_brew() {
  if command -v brew >/dev/null 2>&1; then
    return
  fi
  he_log_err "Homebrew is required. Install Homebrew first: https://brew.sh"
  exit 1
}
