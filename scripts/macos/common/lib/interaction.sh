#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

he_prompt_choice() {
  local __result_var="$1"
  local prompt="$2"
  shift 2
  local options=("$@")

  if [[ "${#options[@]}" -eq 0 ]]; then
    he_log_err "No options supplied for interactive choice."
    exit 2
  fi

  local selection=""
  while true; do
    echo -e "${HE_C_BOLD}${prompt}${HE_C_RESET}"
    local idx
    for idx in "${!options[@]}"; do
      printf "  %d) %s\n" "$((idx + 1))" "${options[$idx]}"
    done
    read -r -p "Select an option [1-${#options[@]}]: " selection
    if [[ "${selection}" =~ ^[0-9]+$ ]] && ((selection >= 1 && selection <= ${#options[@]})); then
      printf -v "${__result_var}" "%s" "${options[$((selection - 1))]}"
      return
    fi
    he_log_warn "Invalid selection. Please try again."
  done
}

he_prompt_value() {
  local __result_var="$1"
  local prompt="$2"
  local default_value="${3:-}"
  local input_value=""

  if [[ -n "${default_value}" ]]; then
    read -r -p "${prompt} [${default_value}]: " input_value
    input_value="${input_value:-${default_value}}"
  else
    read -r -p "${prompt}: " input_value
  fi
  printf -v "${__result_var}" "%s" "${input_value}"
}
