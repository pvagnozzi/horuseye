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
  deploy-release.sh [--targets all|windows|linux|macos[,..]] [--ref <git-ref>] [--workflow <file>]

DESCRIPTION
  Trigger the GitHub Actions release workflow from an ephemeral Docker container.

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

he_require_command "docker" "'docker' CLI is required."

docker run --rm \
  --volume "${REPO_ROOT}:/repo:ro" \
  --workdir /repo \
  --env GH_TOKEN="${GH_TOKEN:-}" \
  --env GITHUB_TOKEN="${GITHUB_TOKEN:-}" \
  --env TARGETS="${targets}" \
  --env REF="${ref}" \
  --env WORKFLOW="${workflow}" \
  --entrypoint sh \
  ghcr.io/cli/cli:latest \
  -lc '
  set -euo pipefail
  if [ -z "${GH_TOKEN:-}" ] && [ -z "${GITHUB_TOKEN:-}" ]; then
    echo "ERROR: set GH_TOKEN or GITHUB_TOKEN in host environment before running this script." >&2
    exit 2
  fi

  if [ -n "${REF:-}" ]; then
    gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}" --ref "${REF}"
  else
    gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}"
  fi
'
