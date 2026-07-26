# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Cyan
}

function Write-Ok {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Warn {
    param([string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Ensure-Admin {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ScriptPath,
        [Parameter(Mandatory = $true)]
        [string[]]$ForwardedArguments
    )
    $currentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentIdentity)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if ($isAdmin) {
        return
    }

    Write-Step "Requesting administrator privileges..."
    $argList = @(
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", "`"$ScriptPath`""
    ) + $ForwardedArguments
    Start-Process -FilePath "powershell.exe" -ArgumentList $argList -Verb RunAs | Out-Null
    exit 0
}

function Ensure-Winget {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Ok "winget is available."
        return
    }
    throw "winget is required. Install App Installer from Microsoft Store."
}

function Ensure-WingetPackage {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Id
    )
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
    param(
        [Parameter(Mandatory = $true)]
        [string]$FeatureName
    )
    $feature = Get-WindowsOptionalFeature -Online -FeatureName $FeatureName
    if ($feature.State -eq "Enabled") {
        Write-Ok "$FeatureName already enabled."
        return
    }

    Write-Step "Enabling $FeatureName..."
    Enable-WindowsOptionalFeature -Online -FeatureName $FeatureName -All -NoRestart | Out-Null
    Write-Ok "$FeatureName enabled."
}

function Get-RepoRootFromScript {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ScriptRoot,
        [Parameter(Mandatory = $true)]
        [int]$LevelsUp
    )
    $path = $ScriptRoot
    for ($i = 0; $i -lt $LevelsUp; $i++) {
        $path = Join-Path $path ".."
    }
    return (Resolve-Path $path)
}
