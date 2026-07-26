#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
if command -v code >/dev/null 2>&1; then
  he_log_ok "Visual Studio Code is already installed."
  exit 0
fi

he_log_info "Installing Visual Studio Code..."
brew install --cask visual-studio-code
he_log_ok "Visual Studio Code installed."
