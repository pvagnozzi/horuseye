#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"

print_help() {
  cat <<'EOF'
SYNOPSIS
  bootstrap_uv_toolchain.sh [--help]

DESCRIPTION
  Install and verify the minimum Python development toolchain required by sync-venv:
  Homebrew + Python + uv. The script reuses existing setup modules from setup_devenv.sh.

OPTIONS
  -h, --help  Show this help message
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

he_log_banner "macOS uv toolchain bootstrap"
he_log_progress_init 2
he_log_progress_step "Ensuring Homebrew is installed"
bash "${SCRIPT_DIR}/modules/install_homebrew.sh"
he_log_progress_step "Installing Python + uv"
bash "${SCRIPT_DIR}/modules/install_python_devenv.sh"
he_log_ok "uv toolchain bootstrap completed."
