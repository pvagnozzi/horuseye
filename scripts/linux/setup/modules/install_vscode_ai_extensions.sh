#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

he_require_command "code" "Visual Studio Code CLI ('code') is required to install extensions."

he_log_info "Installing Visual Studio Code extensions: GitHub Copilot, Copilot Chat, pi.dev..."
code --install-extension GitHub.copilot --force >/dev/null
code --install-extension GitHub.copilot-chat --force >/dev/null
code --install-extension pi.dev --force >/dev/null
he_log_ok "Visual Studio Code AI extensions installed."
