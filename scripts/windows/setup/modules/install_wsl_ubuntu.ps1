# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

$wslDistros = wsl --list --quiet 2>$null
if ($wslDistros -match "(?im)^Ubuntu$") {
    Write-Ok "WSL Ubuntu is already installed."
}
else {
    Write-Step "Installing Ubuntu for WSL..."
    wsl --install -d Ubuntu --no-launch
    Write-Ok "WSL Ubuntu installation requested."
}

Write-Step "Updating Ubuntu packages inside WSL..."
try {
    wsl -d Ubuntu -- bash -lc "sudo apt-get update && sudo apt-get -y upgrade"
    Write-Ok "Ubuntu packages updated."
}
catch {
    Write-Warn "Ubuntu upgrade skipped: $($_.Exception.Message)"
}
