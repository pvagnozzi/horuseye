#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

docker build \
  --file Dockerfile \
  --target runtime \
  --tag edge-vision:latest \
  .

echo "Docker multi-stage image build completed."
