#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="${WORKSPACE_FOLDER:-$(cd "${SCRIPT_DIR}/../.." && pwd)}"
VENV_DIR="${ROOT_DIR}/.venv"

if [[ ! -d "${VENV_DIR}" ]]; then
  uv venv "${VENV_DIR}"
fi

if [[ "${VIRTUAL_ENV:-}" != "${VENV_DIR}" ]]; then
  # shellcheck disable=SC1091
  source "${VENV_DIR}/bin/activate"
fi

uv pip install --python "${VENV_DIR}/bin/python" --upgrade -r "${ROOT_DIR}/requirements.txt"
uv pip install --python "${VENV_DIR}/bin/python" --upgrade -r "${ROOT_DIR}/requirements-dev.txt"
