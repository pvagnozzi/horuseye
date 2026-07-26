#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
if [[ -d "/Applications/PyCharm CE.app" || -d "/Applications/PyCharm.app" ]]; then
  he_log_ok "PyCharm is already installed."
  exit 0
fi

he_log_info "Installing PyCharm Community..."
brew install --cask pycharm-ce
he_log_ok "PyCharm Community installed."
