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
  deploy-release.sh [--targets all|windows|linux|macos[,..]] [--ref <git-ref>] [--workflow <file>] [--interactive]

DESCRIPTION
  Trigger the GitHub Actions release workflow from an ephemeral Docker container.

OPTIONS
  --targets   Comma-separated targets. Default: all
  --ref       Branch/tag/SHA to build. Default: repository default
  --workflow  Workflow filename. Default: release-on-pr-close.yml
  --interactive  Prompt values in interactive mode
  -h, --help  Show this help message
EOF
}

targets="all"
ref=""
workflow="release-on-pr-close.yml"
interactive_requested=0

if [[ $# -eq 0 ]] && he_is_interactive_tty; then
  interactive_requested=1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --targets)
      if [[ -n "${2:-}" ]]; then
        targets="${2}"
        shift 2
        continue
      fi
      if he_is_interactive_tty; then
        interactive_requested=1
        shift 1
        continue
      fi
      he_log_err "--targets requires a value."
      exit 2
      ;;
    --ref)
      if [[ -n "${2:-}" ]]; then
        ref="${2}"
        shift 2
        continue
      fi
      if he_is_interactive_tty; then
        interactive_requested=1
        shift 1
        continue
      fi
      he_log_err "--ref requires a value."
      exit 2
      ;;
    --workflow)
      if [[ -n "${2:-}" ]]; then
        workflow="${2}"
        shift 2
        continue
      fi
      if he_is_interactive_tty; then
        interactive_requested=1
        shift 1
        continue
      fi
      he_log_err "--workflow requires a value."
      exit 2
      ;;
    --interactive)
      interactive_requested=1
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

if [[ "${interactive_requested}" -eq 1 ]] && he_is_interactive_tty; then
  he_log_banner "Release workflow dispatch"
  he_prompt_value targets "Release targets (all|windows|linux|macos[,..])" "${targets}"
  he_prompt_value ref "Git reference (optional)" "${ref}"
  he_prompt_value workflow "Workflow filename" "${workflow}"
fi

he_require_command "docker" "'docker' CLI is required."
he_log_progress_init 2
he_log_progress_step "Validating GitHub token availability"
if [[ -z "${GH_TOKEN:-}" && -z "${GITHUB_TOKEN:-}" ]]; then
  he_log_err "Set GH_TOKEN or GITHUB_TOKEN in your environment before dispatching a release."
  exit 2
fi
he_log_progress_step "Dispatching workflow '${workflow}' with targets '${targets}'"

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
  if [ -n "${REF:-}" ]; then
    gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}" --ref "${REF}"
  else
    gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}"
  fi
'

he_log_ok "Release workflow dispatched successfully."
