#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/lib/colors.sh"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/lib/logging.sh"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/lib/system.sh"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/lib/privilege.sh"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/lib/interaction.sh"
