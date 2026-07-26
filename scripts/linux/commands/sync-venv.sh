#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"
REPO_ROOT="$(he_repo_root_from_script_dir "${SCRIPT_DIR}" 3)"
VENV_DIR="${REPO_ROOT}/.venv"
REQ_FILE="${REPO_ROOT}/requirements-dev.txt"

print_help() {
  cat <<'EOF'
SYNOPSIS
  sync-venv.sh [--help]

DESCRIPTION
  Ensure .venv exists using uv, activate it when not active, then install/upgrade pip packages.
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

he_require_command "uv" "uv is required."

if [[ ! -d "${VENV_DIR}" ]]; then
  he_log_info "Creating virtual environment at ${VENV_DIR}..."
  uv venv "${VENV_DIR}"
  he_log_ok "Virtual environment created."
else
  he_log_ok "Virtual environment already exists at ${VENV_DIR}."
fi

if [[ "${VIRTUAL_ENV:-}" != "${VENV_DIR}" ]]; then
  he_log_info "Activating virtual environment..."
  # shellcheck source=/dev/null
  source "${VENV_DIR}/bin/activate"
  he_log_ok "Virtual environment activated in current script shell."
else
  he_log_ok "Virtual environment is already active."
fi

if [[ ! -f "${REQ_FILE}" ]]; then
  REQ_FILE="${REPO_ROOT}/requirements.txt"
fi

he_log_info "Upgrading pip..."
uv pip install --python "${VENV_DIR}" --upgrade pip
he_log_info "Installing and upgrading packages from $(basename "${REQ_FILE}")..."
uv pip install --python "${VENV_DIR}" --upgrade -r "${REQ_FILE}"
he_log_ok "Python environment synchronized."
