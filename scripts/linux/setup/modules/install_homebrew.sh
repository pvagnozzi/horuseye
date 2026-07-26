#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v brew >/dev/null 2>&1; then
  he_log_ok "Homebrew is already installed."
  exit 0
fi

pkg_mgr="$(linux_detect_pkg_manager)"
if [[ -z "${pkg_mgr}" ]]; then
  he_log_err "Unable to detect package manager for Homebrew installation."
  exit 1
fi

he_log_info "Installing Homebrew prerequisites..."
case "${pkg_mgr}" in
  apt)
    linux_install_packages "${pkg_mgr}" build-essential procps curl file git
    ;;
  dnf)
    linux_install_packages "${pkg_mgr}" @development-tools procps-ng curl file git
    ;;
  pacman)
    linux_install_packages "${pkg_mgr}" base-devel procps-ng curl file git
    ;;
  *)
    he_log_err "Unsupported package manager for Homebrew prerequisites."
    exit 1
    ;;
esac

he_log_info "Installing Homebrew..."
NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

if [[ -d /home/linuxbrew/.linuxbrew ]]; then
  eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
  if ! grep -Fq "/home/linuxbrew/.linuxbrew/bin/brew shellenv" "${HOME}/.bashrc"; then
    echo 'eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"' >> "${HOME}/.bashrc"
  fi
fi

he_log_ok "Homebrew installed."
