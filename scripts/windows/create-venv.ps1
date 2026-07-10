# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

uv venv .venv
Write-Host "Virtual environment created in .venv"
