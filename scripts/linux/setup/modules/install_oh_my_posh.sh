#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common.sh"

if command -v oh-my-posh >/dev/null 2>&1; then
  he_log_ok "Oh My Posh is already installed."
else
  he_log_info "Installing Oh My Posh..."
  curl -s https://ohmyposh.dev/install.sh | he_run_privileged bash -s -- -d /usr/local/bin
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

init_line='eval "$(oh-my-posh init bash --config ~/.poshthemes/M365Princess.omp.json)"'
rc_file="${HOME}/.bashrc"
if [[ "${SHELL:-}" == *"zsh" ]]; then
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

default_shell="$(getent passwd "${USER}" | cut -d: -f7)"
if [[ -n "${SHELL:-}" && "${SHELL}" != "${default_shell}" ]]; then
  he_run_privileged chsh -s "${SHELL}" "${USER}" || he_log_warn "Could not change default shell to ${SHELL}."
fi
