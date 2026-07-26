#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"
REPO_ROOT="$(he_repo_root_from_script_dir "${SCRIPT_DIR}" 3)"
VENV_DIR="${REPO_ROOT}/.venv"
BOOTSTRAP_UV=1

print_help() {
  cat <<'EOF'
SYNOPSIS
  sync-venv.sh [--bootstrap-uv|--no-bootstrap-uv] [--help]

DESCRIPTION
  Ensure .venv exists and synchronize project dependencies with uv.
  If uv is missing, optionally bootstrap Homebrew + Python + uv using setup modules.

OPTIONS
  --bootstrap-uv     Auto-bootstrap uv toolchain when missing (default)
  --no-bootstrap-uv  Fail if uv is missing
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --bootstrap-uv)
      BOOTSTRAP_UV=1
      shift
      ;;
    --no-bootstrap-uv)
      BOOTSTRAP_UV=0
      shift
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    *)
      he_log_err "Unknown argument: $1"
      print_help
      exit 2
      ;;
  esac
done

he_log_banner "Python virtual environment synchronization"
if ! command -v uv >/dev/null 2>&1; then
  if [[ "${BOOTSTRAP_UV}" -eq 1 ]]; then
    he_log_warn "uv is not available. Bootstrapping required toolchain..."
    bash "${SCRIPT_DIR}/../setup/bootstrap_uv_toolchain.sh"
  fi
fi
he_require_command "uv" "uv is required. Run scripts/macos/setup/bootstrap_uv_toolchain.sh first."

he_log_progress_init 3
if [[ ! -d "${VENV_DIR}" ]]; then
  he_log_progress_step "Creating virtual environment at ${VENV_DIR}"
  uv venv "${VENV_DIR}"
else
  he_log_progress_step "Virtual environment already exists at ${VENV_DIR}"
fi

if [[ "${VIRTUAL_ENV:-}" != "${VENV_DIR}" ]]; then
  he_log_progress_step "Activating virtual environment in script shell"
  # shellcheck source=/dev/null
  source "${VENV_DIR}/bin/activate"
else
  he_log_progress_step "Virtual environment is already active"
fi

he_log_progress_step "Synchronizing dependencies with uv sync --group dev"
uv sync --project "${REPO_ROOT}" --group dev
he_log_ok "Python environment synchronized."
