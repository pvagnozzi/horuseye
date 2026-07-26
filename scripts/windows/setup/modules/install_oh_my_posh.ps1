# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Ensure-WingetPackage -Id "JanDeDobbeleer.OhMyPosh"

$themeDir = Join-Path $HOME ".poshthemes"
$themeFile = Join-Path $themeDir "M365Princess.omp.json"
if (-not (Test-Path $themeDir)) {
    New-Item -Path $themeDir -ItemType Directory -Force | Out-Null
}

if (-not (Test-Path $themeFile)) {
    Write-Step "Downloading M365Princess theme..."
    Invoke-WebRequest -Uri "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/M365Princess.omp.json" -OutFile $themeFile
    Write-Ok "Theme downloaded."
}
else {
    Write-Ok "M365Princess theme already present."
}

$profilePaths = @($PROFILE.CurrentUserCurrentHost, $PROFILE.CurrentUserAllHosts)
$initLine = 'oh-my-posh init pwsh --config "$HOME\.poshthemes\M365Princess.omp.json" | Invoke-Expression'

foreach ($profilePath in $profilePaths) {
    $profileDir = Split-Path -Parent $profilePath
    if (-not (Test-Path $profileDir)) {
        New-Item -Path $profileDir -ItemType Directory -Force | Out-Null
    }
    if (-not (Test-Path $profilePath)) {
        New-Item -Path $profilePath -ItemType File -Force | Out-Null
    }

    $content = Get-Content -Path $profilePath -Raw
    if ($content -notmatch [Regex]::Escape("oh-my-posh init")) {
        Add-Content -Path $profilePath -Value "`n# HorusEye: Oh My Posh init`n$initLine`n"
        Write-Ok "Configured Oh My Posh in $profilePath."
    }
    else {
        Write-Ok "Oh My Posh init already configured in $profilePath."
    }
}
