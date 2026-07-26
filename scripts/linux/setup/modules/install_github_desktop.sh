#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v github-desktop >/dev/null 2>&1; then
  he_log_ok "GitHub Desktop is already installed."
  exit 0
fi

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for GitHub Desktop installation."
  exit 1
fi

he_log_info "Installing GitHub Desktop..."
case "${pkg_mgr}" in
  apt)
    he_run_privileged apt-get update
    he_run_privileged apt-get install -y wget gpg
    if [[ ! -f /etc/apt/sources.list.d/shiftkey-packages.list ]]; then
      wget -qO- https://apt.packages.shiftkey.dev/gpg.key | gpg --dearmor > /tmp/shiftkey-packages.gpg
      he_run_privileged install -D -o root -g root -m 644 /tmp/shiftkey-packages.gpg /usr/share/keyrings/shiftkey-packages.gpg
      echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/shiftkey-packages.gpg] https://apt.packages.shiftkey.dev/ubuntu/ any main" \
        | he_run_privileged tee /etc/apt/sources.list.d/shiftkey-packages.list >/dev/null
    fi
    he_run_privileged apt-get update
    he_run_privileged apt-get install -y github-desktop
    ;;
  dnf)
    linux_install_packages "${pkg_mgr}" github-desktop
    ;;
  pacman)
    linux_install_packages "${pkg_mgr}" github-desktop
    ;;
  *)
    he_log_err "Unsupported package manager for GitHub Desktop installation."
    exit 1
    ;;
esac
he_log_ok "GitHub Desktop installed."
