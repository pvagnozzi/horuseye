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
  🛠️ Idempotent Linux development environment setup.
  Installs:
    - Visual Studio Code
    - Docker (default) or Podman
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

if [[ "${EUID}" -eq 0 ]]; then
  SUDO_CMD=""
elif command -v sudo >/dev/null 2>&1; then
  SUDO_CMD="sudo"
else
  log_err "This script needs root privileges but sudo is not available."
  exit 1
fi

run_privileged() {
  if [[ -n "${SUDO_CMD}" ]]; then
    ${SUDO_CMD} "$@"
  else
    "$@"
  fi
}

detect_pkg_manager() {
  if command -v apt-get >/dev/null 2>&1; then
    echo "apt"
  elif command -v dnf >/dev/null 2>&1; then
    echo "dnf"
  elif command -v pacman >/dev/null 2>&1; then
    echo "pacman"
  else
    echo ""
  fi
}

ensure_vscode() {
  if command -v code >/dev/null 2>&1; then
    log_ok "Visual Studio Code is already installed."
    return
  fi

  local pkg_mgr
  pkg_mgr="$(detect_pkg_manager)"
  log_info "Installing Visual Studio Code..."

  case "${pkg_mgr}" in
    apt)
      run_privileged apt-get update
      run_privileged apt-get install -y wget gpg apt-transport-https
      if [[ ! -f /etc/apt/sources.list.d/vscode.list ]]; then
        wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > /tmp/packages.microsoft.gpg
        run_privileged install -D -o root -g root -m 644 /tmp/packages.microsoft.gpg /etc/apt/keyrings/packages.microsoft.gpg
        echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" | run_privileged tee /etc/apt/sources.list.d/vscode.list >/dev/null
      fi
      run_privileged apt-get update
      run_privileged apt-get install -y code
      ;;
    dnf)
      run_privileged rpm --import https://packages.microsoft.com/keys/microsoft.asc
      run_privileged sh -c 'cat > /etc/yum.repos.d/vscode.repo <<EOF
[code]
name=Visual Studio Code
baseurl=https://packages.microsoft.com/yumrepos/vscode
enabled=1
gpgcheck=1
gpgkey=https://packages.microsoft.com/keys/microsoft.asc
EOF'
      run_privileged dnf check-update || true
      run_privileged dnf install -y code
      ;;
    pacman)
      run_privileged pacman -Syu --noconfirm code
      ;;
    *)
      log_err "Unsupported package manager for VS Code install."
      exit 1
      ;;
  esac
  log_ok "Visual Studio Code installed."
}

ensure_container_engine() {
  if [[ "${CONTAINER_ENGINE}" == "docker" ]]; then
    if command -v docker >/dev/null 2>&1; then
      log_ok "Docker is already installed."
      return
    fi
    log_info "Installing Docker..."
    curl -fsSL https://get.docker.com | run_privileged sh
    if id -nG "${USER}" | grep -qw docker; then
      :
    else
      run_privileged usermod -aG docker "${USER}" || true
      log_warn "Added ${USER} to docker group. Re-login may be required."
    fi
    log_ok "Docker installed."
    return
  fi

  if command -v podman >/dev/null 2>&1; then
    log_ok "Podman is already installed."
    return
  fi

  local pkg_mgr
  pkg_mgr="$(detect_pkg_manager)"
  log_info "Installing Podman..."
  case "${pkg_mgr}" in
    apt)
      run_privileged apt-get update
      run_privileged apt-get install -y podman
      ;;
    dnf)
      run_privileged dnf install -y podman
      ;;
    pacman)
      run_privileged pacman -Syu --noconfirm podman
      ;;
    *)
      log_err "Unsupported package manager for Podman install."
      exit 1
      ;;
  esac
  log_ok "Podman installed."
}

ensure_devcontainer_cli() {
  if command -v devcontainer >/dev/null 2>&1; then
    log_ok "devcontainer CLI is already installed."
    return
  fi

  local pkg_mgr
  pkg_mgr="$(detect_pkg_manager)"
  log_info "Installing Node.js + npm for devcontainer CLI..."
  case "${pkg_mgr}" in
    apt)
      run_privileged apt-get update
      run_privileged apt-get install -y nodejs npm
      ;;
    dnf)
      run_privileged dnf install -y nodejs npm
      ;;
    pacman)
      run_privileged pacman -Syu --noconfirm nodejs npm
      ;;
    *)
      log_err "Unsupported package manager for Node.js/npm install."
      exit 1
      ;;
  esac

  run_privileged npm install -g @devcontainers/cli
  log_ok "devcontainer CLI installed."
}

ensure_oh_my_posh() {
  if command -v oh-my-posh >/dev/null 2>&1; then
    log_ok "Oh My Posh is already installed."
  else
    log_info "Installing Oh My Posh..."
    curl -s https://ohmyposh.dev/install.sh | run_privileged bash -s -- -d /usr/local/bin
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

  local init_line='eval "$(oh-my-posh init bash --config ~/.poshthemes/M365Princess.omp.json)"'
  local rc_file
  rc_file="${HOME}/.bashrc"
  if [[ "${SHELL:-}" == *"zsh" ]]; then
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
  default_shell="$(getent passwd "${USER}" | cut -d: -f7)"
  if [[ -n "${SHELL:-}" && "${SHELL}" != "${default_shell}" ]]; then
    run_privileged chsh -s "${SHELL}" "${USER}" || log_warn "Could not change default shell to ${SHELL}."
  fi
}

echo -e "${C_BOLD}🚀 HorusEye Linux Dev Environment Setup${C_RESET}"
ensure_vscode
ensure_container_engine
ensure_devcontainer_cli
ensure_oh_my_posh
log_ok "Setup completed successfully."
