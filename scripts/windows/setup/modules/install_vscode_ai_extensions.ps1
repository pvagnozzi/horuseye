# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

$codeCommand = Get-Command code -ErrorAction SilentlyContinue
if ($null -ne $codeCommand) {
    $codeCli = $codeCommand.Source
}
else {
    $fallback = Join-Path $env:LOCALAPPDATA "Programs\Microsoft VS Code\bin\code.cmd"
    if (Test-Path $fallback) {
        $codeCli = $fallback
    }
    else {
        throw "Visual Studio Code CLI ('code') not found. Install VS Code first."
    }
}

Write-Step "Installing Visual Studio Code extensions: GitHub Copilot, Copilot Chat, pi.dev..."
& $codeCli --install-extension GitHub.copilot --force
& $codeCli --install-extension GitHub.copilot-chat --force
& $codeCli --install-extension pi.dev --force
Write-Ok "Visual Studio Code AI extensions installed."
