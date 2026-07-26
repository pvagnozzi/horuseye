# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI is required."
}

docker build `
  --file Dockerfile `
  --target runtime `
  --tag edge-vision:latest `
  .

Write-Host "Docker multi-stage image build completed."
