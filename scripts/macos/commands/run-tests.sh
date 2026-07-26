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
  run-tests.sh [--help]

DESCRIPTION
  Run tests inside an ephemeral Docker container.
  The repository is mounted read-only and no host artifacts are created.

OPTIONS
  -h, --help  Show this help message
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

he_require_command "docker" "'docker' CLI is required."
he_log_banner "Containerized test run"
he_log_progress_init 2
he_log_progress_step "Preparing ephemeral Python test container"

docker run --rm \
  --volume "${REPO_ROOT}:/repo:ro" \
  --workdir / \
  --entrypoint bash \
  python:3.11-slim \
  -lc '
  set -euo pipefail
  apt-get update >/dev/null
  apt-get install -y --no-install-recommends curl >/dev/null
  rm -rf /var/lib/apt/lists/*
  curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
  export PATH="$HOME/.local/bin:$PATH"
  mkdir -p /workspace
  cp -a /repo/. /workspace
  cd /workspace
  uv sync --extra dev
  PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run pytest
'

he_log_progress_step "Collecting test results"
he_log_ok "Tests completed successfully."
