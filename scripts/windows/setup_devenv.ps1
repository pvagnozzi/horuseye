# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Idempotent Windows development environment bootstrap for HorusEye.

.DESCRIPTION
🛠️ Installs and configures:
- Visual Studio Code
- Docker Desktop (default) or Podman Desktop
- Node.js + npm + devcontainer CLI
- Oh My Posh + M365Princess theme
- WSL with Ubuntu
- Hyper-V support

Also upgrades installed packages and updates Ubuntu packages in WSL.

.PARAMETER ContainerEngine
Container engine to install. Allowed values: docker, podman. Default: docker.

.EXAMPLE
.\scripts\windows\setup_devenv.ps1

.EXAMPLE
.\scripts\windows\setup_devenv.ps1 -ContainerEngine podman
#>
[CmdletBinding()]
param(
    [ValidateSet("docker", "podman")]
    [string]$ContainerEngine = "docker"
)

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
        "-File", "`"$PSCommandPath`"",
        "-ContainerEngine", $ContainerEngine
    )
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

function Ensure-DevcontainerCli {
    if (Get-Command devcontainer -ErrorAction SilentlyContinue) {
        Write-Ok "devcontainer CLI is already installed."
        return
    }

    Ensure-WingetPackage -Id "OpenJS.NodeJS.LTS"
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
            throw "npm not found after Node.js installation."
        }
    }

    Write-Step "Installing devcontainer CLI..."
    & $npmCmd install -g @devcontainers/cli
    Write-Ok "devcontainer CLI installed."
}

function Ensure-WSLUbuntu {
    $wslDistros = wsl --list --quiet 2>$null
    if ($wslDistros -match "(?im)^Ubuntu$") {
        Write-Ok "WSL Ubuntu is already installed."
        return
    }

    Write-Step "Installing Ubuntu for WSL..."
    wsl --install -d Ubuntu --no-launch
    Write-Ok "WSL Ubuntu installation requested."
}

function Ensure-OhMyPoshConfig {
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
}

function Ensure-UbuntuUpgrade {
    Write-Step "Updating Ubuntu packages inside WSL..."
    try {
        wsl -d Ubuntu -- bash -lc "sudo apt-get update && sudo apt-get -y upgrade"
        Write-Ok "Ubuntu packages updated."
    }
    catch {
        Write-Warn "Ubuntu upgrade skipped: $($_.Exception.Message)"
    }
}

function Set-DefaultShellFor-WindowsTerminal {
    $settingsPath = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json"
    if (-not (Test-Path $settingsPath)) {
        Write-Warn "Windows Terminal settings not found. Skipping default profile update."
        return
    }

    try {
        $json = Get-Content -Path $settingsPath -Raw | ConvertFrom-Json
        $pwshProfile = $json.profiles.list | Where-Object {
            $_.commandline -match '(?i)pwsh(\.exe)?'
        } | Select-Object -First 1

        if (-not $pwshProfile) {
            Write-Warn "No pwsh profile found in Windows Terminal settings."
            return
        }

        if ($json.defaultProfile -eq $pwshProfile.guid) {
            Write-Ok "Windows Terminal default profile already set to pwsh."
            return
        }

        $json.defaultProfile = $pwshProfile.guid
        $json | ConvertTo-Json -Depth 20 | Set-Content -Path $settingsPath -Encoding UTF8
        Write-Ok "Windows Terminal default profile set to pwsh."
    }
    catch {
        Write-Warn "Could not update Windows Terminal settings automatically: $($_.Exception.Message)"
    }
}

Write-Host "🚀 HorusEye Windows Dev Environment Setup" -ForegroundColor Magenta
Ensure-Admin
Ensure-Winget

Ensure-WindowsFeature -FeatureName "Microsoft-Windows-Subsystem-Linux"
Ensure-WindowsFeature -FeatureName "VirtualMachinePlatform"
Ensure-WindowsFeature -FeatureName "Microsoft-Hyper-V-All"

Ensure-WingetPackage -Id "Microsoft.VisualStudioCode"
if ($ContainerEngine -eq "docker") {
    Ensure-WingetPackage -Id "Docker.DockerDesktop"
}
else {
    Ensure-WingetPackage -Id "RedHat.Podman-Desktop"
}
Ensure-WingetPackage -Id "JanDeDobbeleer.OhMyPosh"
Ensure-DevcontainerCli

Write-Step "Upgrading installed packages with winget..."
winget upgrade --all --silent --accept-source-agreements --accept-package-agreements
Write-Ok "winget packages upgraded."

Ensure-WSLUbuntu
Ensure-UbuntuUpgrade
Ensure-OhMyPoshConfig
Set-DefaultShellFor-WindowsTerminal

Write-Warn "A reboot may be required to finalize WSL/Hyper-V enablement."
Write-Ok "Setup completed successfully."
