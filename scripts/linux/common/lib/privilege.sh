#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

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
