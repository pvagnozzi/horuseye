# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

if (Get-Command devcontainer -ErrorAction SilentlyContinue) {
    Write-Ok "devcontainer CLI is already installed."
    exit 0
}

$npmCmd = $null
$npmCommand = Get-Command npm -ErrorAction SilentlyContinue
if ($null -ne $npmCommand) {
    $npmCmd = $npmCommand.Source
}
if ([string]::IsNullOrWhiteSpace($npmCmd)) {
    $candidate = Join-Path $env:ProgramFiles "nodejs\npm.cmd"
    if (Test-Path $candidate) {
        $npmCmd = $candidate
    }
    else {
        throw "npm not found. Install Node.js first."
    }
}

Write-Step "Installing devcontainer CLI..."
& $npmCmd install -g @devcontainers/cli
Write-Ok "devcontainer CLI installed."
