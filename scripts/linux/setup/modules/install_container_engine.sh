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

if [[ "${CONTAINER_ENGINE}" == "docker" ]]; then
  if command -v docker >/dev/null 2>&1; then
    he_log_ok "Docker is already installed."
    exit 0
  fi
  he_log_info "Installing Docker..."
  curl -fsSL https://get.docker.com | he_run_privileged sh
  if ! id -nG "${USER}" | grep -qw docker; then
    he_run_privileged usermod -aG docker "${USER}" || true
    he_log_warn "Added ${USER} to docker group. Re-login may be required."
  fi
  he_log_ok "Docker installed."
  exit 0
fi

if command -v podman >/dev/null 2>&1; then
  he_log_ok "Podman is already installed."
  exit 0
fi

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for Podman installation."
  exit 1
fi

he_log_info "Installing Podman..."
linux_install_packages "${pkg_mgr}" podman
he_log_ok "Podman installed."
