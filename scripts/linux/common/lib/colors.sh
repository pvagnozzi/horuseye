#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

if [[ -t 1 ]]; then
  HE_C_RESET="\033[0m"
  HE_C_BOLD="\033[1m"
  HE_C_DIM="\033[2m"
  HE_C_BLUE="\033[34m"
  HE_C_GREEN="\033[32m"
  HE_C_YELLOW="\033[33m"
  HE_C_RED="\033[31m"
  HE_C_MAGENTA="\033[35m"
else
  HE_C_RESET=""
  HE_C_BOLD=""
  HE_C_DIM=""
  HE_C_BLUE=""
  HE_C_GREEN=""
  HE_C_YELLOW=""
  HE_C_RED=""
  HE_C_MAGENTA=""
fi
