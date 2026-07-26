#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"
REPO_ROOT="$(he_repo_root_from_script_dir "${SCRIPT_DIR}" 3)"
IMAGE_TAG="edge-vision:latest"
IMAGE_TARGET="runtime"

print_help() {
  cat <<'EOF'
SYNOPSIS
  build-image.sh [--tag <image-tag>] [--target <docker-stage>] [--help]

DESCRIPTION
  Build the HorusEye Docker runtime image using a multi-stage Dockerfile.

OPTIONS
  --tag     Docker image tag (default: edge-vision:latest)
  --target  Dockerfile build target (default: runtime)
  -h, --help  Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --tag)
      if [[ -z "${2:-}" ]]; then
        he_log_err "--tag requires a non-empty value."
        exit 2
      fi
      IMAGE_TAG="${2}"
      shift 2
      ;;
    --target)
      if [[ -z "${2:-}" ]]; then
        he_log_err "--target requires a non-empty value."
        exit 2
      fi
      IMAGE_TARGET="${2}"
      shift 2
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

if [[ -z "${IMAGE_TAG}" || -z "${IMAGE_TARGET}" ]]; then
  he_log_err "--tag and --target cannot be empty."
  exit 2
fi

he_require_command "docker" "'docker' CLI is required."
he_log_banner "Docker build pipeline"
he_log_progress_init 1
he_log_progress_step "Building image ${IMAGE_TAG} (target: ${IMAGE_TARGET})"

docker build \
  --file "${REPO_ROOT}/Dockerfile" \
  --target "${IMAGE_TARGET}" \
  --tag "${IMAGE_TAG}" \
  "${REPO_ROOT}"

he_log_ok "Docker multi-stage image build completed."
