#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v pycharm >/dev/null 2>&1; then
  he_log_ok "PyCharm is already installed."
  exit 0
fi

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for PyCharm installation."
  exit 1
fi

he_log_info "Installing PyCharm Community..."
case "${pkg_mgr}" in
  apt)
    linux_install_packages "${pkg_mgr}" snapd
    he_run_privileged snap install pycharm-community --classic
    ;;
  dnf)
    linux_install_packages "${pkg_mgr}" snapd
    he_run_privileged systemctl enable --now snapd.socket
    he_run_privileged snap install pycharm-community --classic
    ;;
  pacman)
    linux_install_packages "${pkg_mgr}" snapd
    he_run_privileged systemctl enable --now snapd.socket
    he_run_privileged snap install pycharm-community --classic
    ;;
  *)
    he_log_err "Unsupported package manager for PyCharm installation."
    exit 1
    ;;
esac

he_log_ok "PyCharm Community installed."
