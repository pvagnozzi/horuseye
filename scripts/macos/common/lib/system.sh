#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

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

he_is_interactive_tty() {
  [[ -t 0 && -t 1 ]]
}
