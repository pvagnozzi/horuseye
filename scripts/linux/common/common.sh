#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

if [[ -t 1 ]]; then
  HE_C_RESET="\033[0m"
  HE_C_BOLD="\033[1m"
  HE_C_BLUE="\033[34m"
  HE_C_GREEN="\033[32m"
  HE_C_YELLOW="\033[33m"
  HE_C_RED="\033[31m"
else
  HE_C_RESET=""
  HE_C_BOLD=""
  HE_C_BLUE=""
  HE_C_GREEN=""
  HE_C_YELLOW=""
  HE_C_RED=""
fi

he_log_info() { echo -e "${HE_C_BLUE}ℹ️  $*${HE_C_RESET}"; }
he_log_ok() { echo -e "${HE_C_GREEN}✅ $*${HE_C_RESET}"; }
he_log_warn() { echo -e "${HE_C_YELLOW}⚠️  $*${HE_C_RESET}"; }
he_log_err() { echo -e "${HE_C_RED}❌ $*${HE_C_RESET}" >&2; }

he_require_command() {
  local command_name="$1"
  local error_message="$2"
  if command -v "${command_name}" >/dev/null 2>&1; then
    return
  fi
  he_log_err "${error_message}"
  exit 2
}

he_repo_root_from_script_dir() {
  local script_dir="$1"
  local levels_up="$2"
  local root_path="${script_dir}"
  local i
  for ((i = 0; i < levels_up; i++)); do
    root_path="$(cd "${root_path}/.." && pwd)"
  done
  echo "${root_path}"
}

he_init_sudo() {
  if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    HE_SUDO_CMD=""
    return
  fi
  if command -v sudo >/dev/null 2>&1; then
    HE_SUDO_CMD="sudo"
    return
  fi
  he_log_err "This operation needs elevated privileges, but sudo is unavailable."
  exit 1
}

he_run_privileged() {
  if [[ -n "${HE_SUDO_CMD:-}" ]]; then
    ${HE_SUDO_CMD} "$@"
  else
    "$@"
  fi
}
