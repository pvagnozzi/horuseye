# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Write-Step "Installing Homebrew inside WSL Ubuntu (Windows host bridge)..."
$wslDistros = wsl --list --quiet 2>$null
if ($wslDistros -notmatch "(?im)^Ubuntu$") {
    throw "WSL Ubuntu is required before Homebrew installation. Run install_wsl_ubuntu.ps1 first."
}

$brewCheck = wsl -d Ubuntu -- bash -lc "command -v brew >/dev/null 2>&1"
if ($LASTEXITCODE -eq 0) {
    Write-Ok "Homebrew is already installed in WSL Ubuntu."
    exit 0
}

wsl -d Ubuntu -- bash -lc "sudo apt-get update && sudo apt-get install -y build-essential procps curl file git"
wsl -d Ubuntu -- bash -lc 'NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
wsl -d Ubuntu -- bash -lc 'if ! grep -Fq "/home/linuxbrew/.linuxbrew/bin/brew shellenv" ~/.bashrc; then echo '\''eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"'\'' >> ~/.bashrc; fi'
Write-Ok "Homebrew installed in WSL Ubuntu."
