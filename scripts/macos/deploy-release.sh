#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

print_help() {
  cat <<'EOF'
SYNOPSIS
  deploy-release.sh [--targets all|windows|linux|macos[,..]] [--ref <git-ref>] [--workflow <file>]

DESCRIPTION
  Trigger the GitHub Actions release workflow from inside the devcontainer.

OPTIONS
  --targets   Comma-separated targets. Default: all
  --ref       Branch/tag/SHA to build. Default: repository default
  --workflow  Workflow filename. Default: release-on-pr-close.yml
  -h, --help  Show this help message
EOF
}

targets="all"
ref=""
workflow="release-on-pr-close.yml"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --targets)
      targets="${2:-}"
      shift 2
      ;;
    --ref)
      ref="${2:-}"
      shift 2
      ;;
    --workflow)
      workflow="${2:-}"
      shift 2
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      print_help
      exit 2
      ;;
  esac
done

cd "${REPO_ROOT}"
if ! command -v devcontainer >/dev/null 2>&1; then
  echo "ERROR: 'devcontainer' CLI is required." >&2
  echo "Install with: npm install -g @devcontainers/cli" >&2
  exit 2
fi

devcontainer up --workspace-folder "${REPO_ROOT}" >/dev/null

cmd=(uv run python scripts/python/release_orchestrator.py --targets "${targets}" --workflow "${workflow}")
if [[ -n "${ref}" ]]; then
  cmd+=(--ref "${ref}")
fi

devcontainer exec --workspace-folder "${REPO_ROOT}" "${cmd[@]}"
