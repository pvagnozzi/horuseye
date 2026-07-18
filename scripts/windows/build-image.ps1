# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

docker build `
  --file Dockerfile `
  --target runtime `
  --tag edge-vision:latest `
  .

Write-Host "Docker multi-stage image build completed."
