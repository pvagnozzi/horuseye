#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"

linux_detect_pkg_manager() {
  if command -v apt-get >/dev/null 2>&1; then
    echo "apt"
    return
  fi
  if command -v dnf >/dev/null 2>&1; then
    echo "dnf"
    return
  fi
  if command -v pacman >/dev/null 2>&1; then
    echo "pacman"
    return
  fi
  echo ""
}

linux_install_packages() {
  local package_manager="$1"
  shift
  local packages=("$@")

  case "${package_manager}" in
    apt)
      he_run_privileged apt-get update
      he_run_privileged apt-get install -y "${packages[@]}"
      ;;
    dnf)
      he_run_privileged dnf install -y "${packages[@]}"
      ;;
    pacman)
      he_run_privileged pacman -S --noconfirm "${packages[@]}"
      ;;
    *)
      he_log_err "Unsupported package manager: ${package_manager}"
      exit 1
      ;;
  esac
}
