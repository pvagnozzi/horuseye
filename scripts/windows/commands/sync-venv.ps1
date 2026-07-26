# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Ensure .venv exists using uv, activate it when not active, then install/upgrade pip packages.

.EXAMPLE
.\scripts\windows\commands\sync-venv.ps1
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
$repoRoot = Get-RepoRootFromScript -ScriptRoot $PSScriptRoot -LevelsUp 3
$venvPath = Join-Path $repoRoot ".venv"

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    throw "uv is required."
}

if (-not (Test-Path $venvPath)) {
    Write-Step "Creating virtual environment at $venvPath..."
    uv venv $venvPath
    Write-Ok "Virtual environment created."
}
else {
    Write-Ok "Virtual environment already exists at $venvPath."
}

if ($env:VIRTUAL_ENV -ne $venvPath) {
    Write-Step "Activating virtual environment..."
    $activateScript = Join-Path $venvPath "Scripts\Activate.ps1"
    if (-not (Test-Path $activateScript)) {
        throw "Activation script not found: $activateScript"
    }
    . $activateScript
    Write-Ok "Virtual environment activated in current script scope."
}
else {
    Write-Ok "Virtual environment is already active."
}

Write-Step "Upgrading pip..."
uv pip install --python $venvPath --upgrade pip
Write-Step "Synchronizing development dependencies with uv..."
uv sync --project $repoRoot --group dev
Write-Ok "Python environment synchronized."
