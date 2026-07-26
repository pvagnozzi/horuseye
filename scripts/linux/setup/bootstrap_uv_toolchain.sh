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
  Python + uv. The script reuses existing setup modules used by setup_devenv.sh.

OPTIONS
  -h, --help  Show this help message
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

he_init_sudo
he_log_banner "Linux uv toolchain bootstrap"
he_log_progress_init 1
he_log_progress_step "Installing Python + uv with existing setup module"
bash "${SCRIPT_DIR}/modules/install_python_devenv.sh"
he_log_ok "uv toolchain bootstrap completed."
