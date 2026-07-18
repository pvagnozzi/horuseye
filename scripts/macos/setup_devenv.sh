#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

CONTAINER_ENGINE="docker"

if [[ -t 1 ]]; then
  C_RESET="\033[0m"
  C_BOLD="\033[1m"
  C_BLUE="\033[34m"
  C_GREEN="\033[32m"
  C_YELLOW="\033[33m"
  C_RED="\033[31m"
else
  C_RESET=""
  C_BOLD=""
  C_BLUE=""
  C_GREEN=""
  C_YELLOW=""
  C_RED=""
fi

print_help() {
  cat <<'EOF'
SYNOPSIS
  setup_devenv.sh [--container-engine docker|podman] [--help]

DESCRIPTION
  🛠️ Idempotent macOS development environment setup.
  Installs:
    - Visual Studio Code
    - Docker Desktop (default) or Podman
    - Node.js + npm + devcontainer CLI
    - Oh My Posh
  Configures your default shell profile with Oh My Posh + M365Princess theme.

OPTIONS
  --container-engine  Container engine to install (default: docker)
  -h, --help          Show this help and exit
EOF
}

log_info() { echo -e "${C_BLUE}ℹ️  $*${C_RESET}"; }
log_ok() { echo -e "${C_GREEN}✅ $*${C_RESET}"; }
log_warn() { echo -e "${C_YELLOW}⚠️  $*${C_RESET}"; }
log_err() { echo -e "${C_RED}❌ $*${C_RESET}" >&2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --container-engine)
      CONTAINER_ENGINE="${2:-}"
      shift 2
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    *)
      log_err "Unknown argument: $1"
      print_help
      exit 2
      ;;
  esac
done

if [[ "${CONTAINER_ENGINE}" != "docker" && "${CONTAINER_ENGINE}" != "podman" ]]; then
  log_err "Invalid --container-engine value: ${CONTAINER_ENGINE}"
  exit 2
fi

if ! command -v brew >/dev/null 2>&1; then
  log_err "Homebrew is required. Install Homebrew first: https://brew.sh"
  exit 1
fi

ensure_vscode() {
  if command -v code >/dev/null 2>&1; then
    log_ok "Visual Studio Code is already installed."
  else
    log_info "Installing Visual Studio Code..."
    brew install --cask visual-studio-code
    log_ok "Visual Studio Code installed."
  fi
}

ensure_container_engine() {
  if [[ "${CONTAINER_ENGINE}" == "docker" ]]; then
    if [[ -d "/Applications/Docker.app" ]]; then
      log_ok "Docker Desktop is already installed."
    else
      log_info "Installing Docker Desktop..."
      brew install --cask docker
      log_ok "Docker Desktop installed."
    fi
    return
  fi

  if command -v podman >/dev/null 2>&1; then
    log_ok "Podman is already installed."
  else
    log_info "Installing Podman..."
    brew install podman
    log_ok "Podman installed."
  fi
}

ensure_devcontainer_cli() {
  if command -v devcontainer >/dev/null 2>&1; then
    log_ok "devcontainer CLI is already installed."
    return
  fi

  if ! command -v npm >/dev/null 2>&1; then
    log_info "Installing Node.js + npm..."
    brew install node
  fi
  log_info "Installing devcontainer CLI..."
  npm install -g @devcontainers/cli
  log_ok "devcontainer CLI installed."
}

ensure_oh_my_posh() {
  if command -v oh-my-posh >/dev/null 2>&1; then
    log_ok "Oh My Posh is already installed."
  else
    log_info "Installing Oh My Posh..."
    brew install jandedobbeleer/oh-my-posh/oh-my-posh
    log_ok "Oh My Posh installed."
  fi

  local theme_dir="${HOME}/.poshthemes"
  local theme_file="${theme_dir}/M365Princess.omp.json"
  mkdir -p "${theme_dir}"
  if [[ -f "${theme_file}" ]]; then
    log_ok "M365Princess theme is already available."
  else
    curl -fsSL "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/M365Princess.omp.json" -o "${theme_file}"
    log_ok "M365Princess theme downloaded."
  fi

  local shell_path="${SHELL:-/bin/zsh}"
  local shell_name
  shell_name="$(basename "${shell_path}")"
  local rc_file
  local init_line
  if [[ "${shell_name}" == "bash" ]]; then
    rc_file="${HOME}/.bash_profile"
    init_line='eval "$(oh-my-posh init bash --config ~/.poshthemes/M365Princess.omp.json)"'
  else
    rc_file="${HOME}/.zshrc"
    init_line='eval "$(oh-my-posh init zsh --config ~/.poshthemes/M365Princess.omp.json)"'
  fi

  touch "${rc_file}"
  if grep -Fq "oh-my-posh init" "${rc_file}"; then
    log_ok "Oh My Posh init already configured in ${rc_file}."
  else
    {
      echo ""
      echo "# HorusEye: Oh My Posh init"
      echo "${init_line}"
    } >> "${rc_file}"
    log_ok "Configured Oh My Posh in ${rc_file}."
  fi

  local default_shell
  default_shell="$(dscl . -read "/Users/${USER}" UserShell 2>/dev/null | awk '{print $2}')"
  if [[ -n "${shell_path}" && "${default_shell}" != "${shell_path}" ]]; then
    chsh -s "${shell_path}" || log_warn "Could not change default shell to ${shell_path}."
  fi
}

echo -e "${C_BOLD}🚀 HorusEye macOS Dev Environment Setup${C_RESET}"
ensure_vscode
ensure_container_engine
ensure_devcontainer_cli
ensure_oh_my_posh
log_ok "Setup completed successfully."
