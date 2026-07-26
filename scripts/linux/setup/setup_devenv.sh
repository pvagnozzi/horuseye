#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"

CONTAINER_ENGINE="docker"

print_help() {
  cat <<'EOF'
SYNOPSIS
  setup_devenv.sh [--container-engine docker|podman] [--help]

DESCRIPTION
  🛠️ Idempotent Linux development environment setup orchestrator.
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

OPTIONS
  --container-engine  Container engine to install (default: docker)
  -h, --help          Show this help and exit
EOF
}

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
      he_log_err "Unknown argument: $1"
      print_help
      exit 2
      ;;
  esac
done

if [[ "${CONTAINER_ENGINE}" != "docker" && "${CONTAINER_ENGINE}" != "podman" ]]; then
  he_log_err "Invalid --container-engine value: ${CONTAINER_ENGINE}"
  exit 2
fi

he_init_sudo
echo -e "${HE_C_BOLD}🚀 HorusEye Linux Dev Environment Setup${HE_C_RESET}"

bash "${SCRIPT_DIR}/modules/install_homebrew.sh"
bash "${SCRIPT_DIR}/modules/install_scoop.sh"
bash "${SCRIPT_DIR}/modules/install_vscode.sh"
bash "${SCRIPT_DIR}/modules/install_vscode_ai_extensions.sh"
bash "${SCRIPT_DIR}/modules/install_github_desktop.sh"
bash "${SCRIPT_DIR}/modules/install_container_engine.sh" "${CONTAINER_ENGINE}"
bash "${SCRIPT_DIR}/modules/install_nodejs.sh"
bash "${SCRIPT_DIR}/modules/install_devcontainer_cli.sh"
bash "${SCRIPT_DIR}/modules/install_python_devenv.sh"
bash "${SCRIPT_DIR}/modules/install_copilot_cli.sh"
bash "${SCRIPT_DIR}/modules/install_oh_my_posh.sh"

he_log_ok "Setup completed successfully."
