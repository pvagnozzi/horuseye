#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"
REPO_ROOT="$(he_repo_root_from_script_dir "${SCRIPT_DIR}" 3)"

print_help() {
  cat <<'EOF'
SYNOPSIS
  install-hooks.sh [--help]

DESCRIPTION
  Configure local Git hooks to use repository hooks from .githooks.

OPTIONS
  -h, --help  Show this help message
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

he_require_command "git" "'git' CLI is required."
he_log_banner "Git hooks setup"
he_log_progress_init 2
he_log_progress_step "Setting core.hooksPath to .githooks"
git -C "${REPO_ROOT}" config core.hooksPath .githooks
he_log_progress_step "Ensuring executable hooks"
chmod +x "${REPO_ROOT}/.githooks/pre-commit" "${REPO_ROOT}/.githooks/commit-msg"
he_log_ok "Git hooks installed from .githooks."
