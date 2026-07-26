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

he_log_info "Installing Homebrew..."
NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

if [[ -x /opt/homebrew/bin/brew ]]; then
  if ! grep -Fq "/opt/homebrew/bin/brew shellenv" "${HOME}/.zprofile"; then
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> "${HOME}/.zprofile"
  fi
elif [[ -x /usr/local/bin/brew ]]; then
  if ! grep -Fq "/usr/local/bin/brew shellenv" "${HOME}/.zprofile"; then
    echo 'eval "$(/usr/local/bin/brew shellenv)"' >> "${HOME}/.zprofile"
  fi
fi

he_log_ok "Homebrew installed."
