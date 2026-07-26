#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"

CONTAINER_ENGINE="podman"
INSTALL_PYCHARM=1

print_help() {
  cat <<'EOF'
SYNOPSIS
  setup_devenv.sh [--container-engine podman|docker] [--no-pycharm] [--interactive] [--help]

DESCRIPTION
  Idempotent Linux development environment setup orchestrator.
  Executes one-module-per-component scripts from scripts/linux/setup/modules:
    - install_homebrew.sh
    - install_scoop.sh
    - install_vscode.sh
    - install_vscode_ai_extensions.sh
    - install_github_desktop.sh
    - install_container_engine.sh
    - install_nodejs.sh
    - install_devcontainer_cli.sh
    - install_python_devenv.sh
    - install_copilot_cli.sh
    - install_oh_my_posh.sh
    - install_pycharm.sh

OPTIONS
  --container-engine  Container engine to install (default: podman)
  --no-pycharm        Skip PyCharm installation (default: install)
  --interactive       Prompt for missing values in interactive mode
  -h, --help          Show this help and exit
EOF
}

interactive_requested=0
if [[ $# -eq 0 ]] && he_is_interactive_tty; then
  interactive_requested=1
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --container-engine)
      if [[ -n "${2:-}" ]]; then
        CONTAINER_ENGINE="${2}"
        shift 2
        continue
      fi
      if he_is_interactive_tty; then
        he_log_warn "Missing value for --container-engine."
        interactive_requested=1
        shift 1
        continue
      fi
      he_log_err "--container-engine requires a value: docker or podman."
      exit 2
      ;;
    --no-pycharm)
      INSTALL_PYCHARM=0
      shift
      ;;
    --interactive)
      interactive_requested=1
      shift
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    *)
      he_log_err "Unknown argument: $1"
      print_help
      exit 2
      ;;
  esac
done

if [[ "${interactive_requested}" -eq 1 ]] && he_is_interactive_tty; then
  he_log_banner "Linux development environment setup"
  he_prompt_choice CONTAINER_ENGINE "Select container engine" "podman" "docker"
fi

if [[ "${CONTAINER_ENGINE}" != "docker" && "${CONTAINER_ENGINE}" != "podman" ]]; then
  he_log_err "Invalid --container-engine value: ${CONTAINER_ENGINE}"
  exit 2
fi

he_init_sudo
he_log_banner "HorusEye Linux Dev Environment Setup"
he_log_progress_init 12

he_log_progress_step "Installing Homebrew support"
bash "${SCRIPT_DIR}/modules/install_homebrew.sh"
he_log_progress_step "Checking Scoop compatibility"
bash "${SCRIPT_DIR}/modules/install_scoop.sh"
he_log_progress_step "Installing Visual Studio Code"
bash "${SCRIPT_DIR}/modules/install_vscode.sh"
he_log_progress_step "Installing Visual Studio Code AI extensions"
bash "${SCRIPT_DIR}/modules/install_vscode_ai_extensions.sh"
he_log_progress_step "Installing GitHub Desktop"
bash "${SCRIPT_DIR}/modules/install_github_desktop.sh"
he_log_progress_step "Installing container engine: ${CONTAINER_ENGINE}"
bash "${SCRIPT_DIR}/modules/install_container_engine.sh" "${CONTAINER_ENGINE}"
he_log_progress_step "Installing Node.js toolchain"
bash "${SCRIPT_DIR}/modules/install_nodejs.sh"
he_log_progress_step "Installing Dev Container CLI"
bash "${SCRIPT_DIR}/modules/install_devcontainer_cli.sh"
he_log_progress_step "Installing Python + uv toolchain"
bash "${SCRIPT_DIR}/modules/install_python_devenv.sh"
he_log_progress_step "Installing GitHub Copilot CLI"
bash "${SCRIPT_DIR}/modules/install_copilot_cli.sh"
he_log_progress_step "Installing Oh My Posh"
bash "${SCRIPT_DIR}/modules/install_oh_my_posh.sh"
if [[ "${INSTALL_PYCHARM}" -eq 1 ]]; then
  he_log_progress_step "Installing PyCharm"
  bash "${SCRIPT_DIR}/modules/install_pycharm.sh"
else
  he_log_progress_step "Skipping PyCharm installation (--no-pycharm)"
fi

he_log_ok "Setup completed successfully."
