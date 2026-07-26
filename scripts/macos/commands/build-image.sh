#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/../common/common.sh"
he_require_command "docker" "'docker' CLI is required."

docker build \
  --file Dockerfile \
  --target runtime \
  --tag edge-vision:latest \
  .

echo "Docker multi-stage image build completed."
