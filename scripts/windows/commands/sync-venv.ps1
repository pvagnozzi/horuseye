# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Ensure .venv exists and synchronize project dependencies with uv.

.DESCRIPTION
If uv is missing, the script can bootstrap Python + uv by invoking
scripts\windows\setup\bootstrap_uv_toolchain.ps1.

.PARAMETER BootstrapUv
Bootstrap Python + uv when uv is not available (default: true).

.PARAMETER NoBootstrapUv
Fail when uv is missing instead of auto-bootstrapping.

.EXAMPLE
.\scripts\windows\commands\sync-venv.ps1
#>
[CmdletBinding()]
param(
    [bool]$BootstrapUv = $true,
    [switch]$NoBootstrapUv
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
$repoRoot = Get-RepoRootFromScript -ScriptRoot $PSScriptRoot -LevelsUp 3
$venvPath = Join-Path $repoRoot ".venv"
$bootstrapScript = Join-Path $repoRoot "scripts\windows\setup\bootstrap_uv_toolchain.ps1"

if ($NoBootstrapUv) {
    $BootstrapUv = $false
}

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    if ($BootstrapUv) {
        Write-Warn "uv is not available. Bootstrapping required toolchain..."
        & $bootstrapScript
    }
}
Ensure-Command -Name "uv" -ErrorMessage "uv is required. Run scripts\windows\setup\bootstrap_uv_toolchain.ps1 first."

Write-Banner "Python virtual environment synchronization"
Start-ProgressLog -Total 3

if (-not (Test-Path $venvPath)) {
    Write-ProgressLog "Creating virtual environment at $venvPath"
    uv venv $venvPath
}
else {
    Write-ProgressLog "Virtual environment already exists at $venvPath"
}

if ($env:VIRTUAL_ENV -ne $venvPath) {
    Write-ProgressLog "Activating virtual environment in script scope"
    $activateScript = Join-Path $venvPath "Scripts\Activate.ps1"
    if (-not (Test-Path $activateScript)) {
        throw "Activation script not found: $activateScript"
    }
    . $activateScript
}
else {
    Write-ProgressLog "Virtual environment is already active"
}

Write-ProgressLog "Synchronizing dependencies with uv sync --group dev"
uv sync --project $repoRoot --group dev
Write-Ok "Python environment synchronized."
