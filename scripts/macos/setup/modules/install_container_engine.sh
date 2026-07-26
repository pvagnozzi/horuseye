#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

CONTAINER_ENGINE="${1:-docker}"
if [[ "${CONTAINER_ENGINE}" != "docker" && "${CONTAINER_ENGINE}" != "podman" ]]; then
  he_log_err "Invalid container engine: ${CONTAINER_ENGINE}."
  exit 2
fi

macos_require_brew
if [[ "${CONTAINER_ENGINE}" == "docker" ]]; then
  if [[ -d "/Applications/Docker.app" ]]; then
    he_log_ok "Docker Desktop is already installed."
    exit 0
  fi

  he_log_info "Installing Docker Desktop..."
  brew install --cask docker
  he_log_ok "Docker Desktop installed."
  exit 0
fi

if command -v podman >/dev/null 2>&1; then
  he_log_ok "Podman is already installed."
  exit 0
fi

he_log_info "Installing Podman..."
brew install podman
he_log_ok "Podman installed."
