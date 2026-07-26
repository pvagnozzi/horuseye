#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
he_log_info "Installing Python development environment..."

if command -v python3 >/dev/null 2>&1; then
  he_log_ok "Python 3 is already installed."
else
  brew install python
  he_log_ok "Python 3 installed."
fi

if command -v uv >/dev/null 2>&1; then
  he_log_ok "uv is already installed."
else
  brew install uv
  he_log_ok "uv installed."
fi

he_log_ok "Python development environment installed."
