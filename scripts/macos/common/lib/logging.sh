#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

HE_PROGRESS_CURRENT=0
HE_PROGRESS_TOTAL=0

he_log_info() { echo -e "${HE_C_BLUE}ℹ️  $*${HE_C_RESET}"; }
he_log_ok() { echo -e "${HE_C_GREEN}✅ $*${HE_C_RESET}"; }
he_log_warn() { echo -e "${HE_C_YELLOW}⚠️  $*${HE_C_RESET}"; }
he_log_err() { echo -e "${HE_C_RED}❌ $*${HE_C_RESET}" >&2; }

he_log_banner() {
  echo -e "${HE_C_BOLD}${HE_C_MAGENTA}🚀 $*${HE_C_RESET}"
}

he_log_progress_init() {
  HE_PROGRESS_CURRENT=0
  HE_PROGRESS_TOTAL="${1:-0}"
}

he_log_progress_step() {
  HE_PROGRESS_CURRENT=$((HE_PROGRESS_CURRENT + 1))
  if [[ "${HE_PROGRESS_TOTAL}" -gt 0 ]]; then
    he_log_info "[${HE_PROGRESS_CURRENT}/${HE_PROGRESS_TOTAL}] $*"
    return
  fi
  he_log_info "[${HE_PROGRESS_CURRENT}] $*"
}
