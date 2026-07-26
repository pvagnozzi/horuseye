#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
if command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1; then
  he_log_ok "Node.js and npm are already installed."
  exit 0
fi

he_log_info "Installing Node.js + npm..."
brew install node
he_log_ok "Node.js and npm installed."
