#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v code >/dev/null 2>&1; then
  he_log_ok "Visual Studio Code is already installed."
  exit 0
fi

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for Visual Studio Code installation."
  exit 1
fi

he_log_info "Installing Visual Studio Code..."
case "${pkg_mgr}" in
  apt)
    linux_install_packages "${pkg_mgr}" wget gpg apt-transport-https
    if [[ ! -f /etc/apt/sources.list.d/vscode.list ]]; then
      wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > /tmp/packages.microsoft.gpg
      he_run_privileged install -D -o root -g root -m 644 /tmp/packages.microsoft.gpg /etc/apt/keyrings/packages.microsoft.gpg
      echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" \
        | he_run_privileged tee /etc/apt/sources.list.d/vscode.list >/dev/null
    fi
    linux_install_packages "${pkg_mgr}" code
    ;;
  dnf)
    he_run_privileged rpm --import https://packages.microsoft.com/keys/microsoft.asc
    he_run_privileged sh -c 'cat > /etc/yum.repos.d/vscode.repo <<EOF
[code]
name=Visual Studio Code
baseurl=https://packages.microsoft.com/yumrepos/vscode
enabled=1
gpgcheck=1
gpgkey=https://packages.microsoft.com/keys/microsoft.asc
EOF'
    he_run_privileged dnf check-update || true
    linux_install_packages "${pkg_mgr}" code
    ;;
  pacman)
    linux_install_packages "${pkg_mgr}" code
    ;;
  *)
    he_log_err "Unsupported package manager for VS Code installation."
    exit 1
    ;;
esac
he_log_ok "Visual Studio Code installed."
