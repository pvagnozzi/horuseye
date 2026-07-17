#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
REPORTS_DIR="${REPO_ROOT}/reports/tests"

print_help() {
  cat <<'EOF'
SYNOPSIS
  run-tests.sh [--help]

DESCRIPTION
  Run tests inside the devcontainer and generate reports under reports/tests:
    - junit.xml
    - coverage.xml
    - pytest.log

OPTIONS
  -h, --help  Show this help message
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  print_help
  exit 0
fi

cd "${REPO_ROOT}"
if ! command -v devcontainer >/dev/null 2>&1; then
  echo "ERROR: 'devcontainer' CLI is required." >&2
  echo "Install with: npm install -g @devcontainers/cli" >&2
  exit 2
fi

mkdir -p "${REPORTS_DIR}"
devcontainer up --workspace-folder "${REPO_ROOT}" >/dev/null
devcontainer exec --workspace-folder "${REPO_ROOT}" bash -lc '
  set -euo pipefail
  mkdir -p reports/tests
  uv run pytest \
    --junitxml=reports/tests/junit.xml \
    --cov=src/edge_vision \
    --cov-report=xml:reports/tests/coverage.xml \
    --cov-report=term-missing \
    2>&1 | tee reports/tests/pytest.log
'
