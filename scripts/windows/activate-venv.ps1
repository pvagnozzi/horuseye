# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\Activate.ps1")) {
    throw "Virtual environment not found. Run scripts\windows\create-venv.ps1 first."
}

. .\.venv\Scripts\Activate.ps1
Write-Host "Virtual environment activated."
