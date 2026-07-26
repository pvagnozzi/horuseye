#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
if [[ -d "/Applications/GitHub Desktop.app" ]]; then
  he_log_ok "GitHub Desktop is already installed."
  exit 0
fi

he_log_info "Installing GitHub Desktop..."
brew install --cask github
he_log_ok "GitHub Desktop installed."
