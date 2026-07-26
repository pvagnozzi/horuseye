# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Ensure-Winget {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Ok "winget is available."
        return
    }
    throw "winget is required. Install App Installer from Microsoft Store."
}

function Ensure-WingetPackage {
    param([Parameter(Mandatory = $true)][string]$Id)

    $installed = winget list --id $Id -e --accept-source-agreements 2>$null
    if ($installed -match [Regex]::Escape($Id)) {
        Write-Ok "$Id is already installed."
        return
    }

    Write-Step "Installing $Id..."
    winget install --id $Id -e --silent --accept-source-agreements --accept-package-agreements
    Write-Ok "$Id installed."
}

function Ensure-WindowsFeature {
    param([Parameter(Mandatory = $true)][string]$FeatureName)

    $feature = Get-WindowsOptionalFeature -Online -FeatureName $FeatureName
    if ($feature.State -eq "Enabled") {
        Write-Ok "$FeatureName already enabled."
        return
    }

    Write-Step "Enabling $FeatureName..."
    Enable-WindowsOptionalFeature -Online -FeatureName $FeatureName -All -NoRestart | Out-Null
    Write-Ok "$FeatureName enabled."
}
