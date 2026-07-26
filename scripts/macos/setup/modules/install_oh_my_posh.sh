#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

macos_require_brew
if command -v oh-my-posh >/dev/null 2>&1; then
  he_log_ok "Oh My Posh is already installed."
else
  he_log_info "Installing Oh My Posh..."
  brew install jandedobbeleer/oh-my-posh/oh-my-posh
  he_log_ok "Oh My Posh installed."
fi

theme_dir="${HOME}/.poshthemes"
theme_file="${theme_dir}/M365Princess.omp.json"
mkdir -p "${theme_dir}"
if [[ -f "${theme_file}" ]]; then
  he_log_ok "M365Princess theme is already available."
else
  curl -fsSL "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/M365Princess.omp.json" -o "${theme_file}"
  he_log_ok "M365Princess theme downloaded."
fi

shell_path="${SHELL:-/bin/zsh}"
shell_name="$(basename "${shell_path}")"
if [[ "${shell_name}" == "bash" ]]; then
  rc_file="${HOME}/.bash_profile"
  init_line='eval "$(oh-my-posh init bash --config ~/.poshthemes/M365Princess.omp.json)"'
else
  rc_file="${HOME}/.zshrc"
  init_line='eval "$(oh-my-posh init zsh --config ~/.poshthemes/M365Princess.omp.json)"'
fi

touch "${rc_file}"
if grep -Fq "oh-my-posh init" "${rc_file}"; then
  he_log_ok "Oh My Posh init already configured in ${rc_file}."
else
  {
    echo ""
    echo "# HorusEye: Oh My Posh init"
    echo "${init_line}"
  } >> "${rc_file}"
  he_log_ok "Configured Oh My Posh in ${rc_file}."
fi

default_shell="$(dscl . -read "/Users/${USER}" UserShell 2>/dev/null | awk '{print $2}')"
if [[ -n "${shell_path}" && "${default_shell}" != "${shell_path}" ]]; then
  chsh -s "${shell_path}" || he_log_warn "Could not change default shell to ${shell_path}."
fi
