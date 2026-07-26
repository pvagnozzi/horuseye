#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for Python development environment installation."
  exit 1
fi

he_log_info "Installing Python development environment..."
case "${pkg_mgr}" in
  apt)
    linux_install_packages "${pkg_mgr}" python3 python3-venv python3-pip
    ;;
  dnf)
    linux_install_packages "${pkg_mgr}" python3 python3-pip
    ;;
  pacman)
    linux_install_packages "${pkg_mgr}" python python-pip
    ;;
  *)
    he_log_err "Unsupported package manager for Python development environment installation."
    exit 1
    ;;
esac

if command -v uv >/dev/null 2>&1; then
  he_log_ok "uv is already installed."
else
  curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
  he_log_ok "uv installed."
fi

he_log_ok "Python development environment installed."
