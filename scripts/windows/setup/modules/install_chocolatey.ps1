# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

if (Get-Command choco -ErrorAction SilentlyContinue) {
    Write-Ok "Chocolatey is already installed."
    exit 0
}

Write-Step "Installing Chocolatey..."
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
Write-Ok "Chocolatey installed."
