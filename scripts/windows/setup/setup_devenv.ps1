# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Idempotent Windows development environment setup orchestrator for HorusEye.

.DESCRIPTION
🛠️ Executes one-module-per-component setup scripts from scripts/windows/setup/modules:
- enable_windows_virtualization.ps1
- install_chocolatey.ps1
- install_scoop.ps1
- install_wsl_ubuntu.ps1
- install_homebrew.ps1
- install_vscode.ps1
- install_vscode_ai_extensions.ps1
- install_github_desktop.ps1
- install_container_engine.ps1
- install_nodejs.ps1
- install_devcontainer_cli.ps1
- install_python_devenv.ps1
- install_copilot_cli.ps1
- install_oh_my_posh.ps1
- upgrade_winget_packages.ps1
- set_windows_terminal_pwsh.ps1

.PARAMETER ContainerEngine
Container engine to install. Allowed values: docker, podman. Default: docker.

.EXAMPLE
.\scripts\windows\setup\setup_devenv.ps1

.EXAMPLE
.\scripts\windows\setup\setup_devenv.ps1 -ContainerEngine podman
#>
[CmdletBinding()]
param(
    [ValidateSet("docker", "podman")]
    [string]$ContainerEngine = "docker"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"

Write-Host "🚀 HorusEye Windows Dev Environment Setup" -ForegroundColor Magenta
Ensure-Admin -ScriptPath $PSCommandPath -ForwardedArguments @("-ContainerEngine", $ContainerEngine)
Ensure-Winget

& "$PSScriptRoot\modules\enable_windows_virtualization.ps1"
& "$PSScriptRoot\modules\install_chocolatey.ps1"
& "$PSScriptRoot\modules\install_scoop.ps1"
& "$PSScriptRoot\modules\install_wsl_ubuntu.ps1"
& "$PSScriptRoot\modules\install_homebrew.ps1"
& "$PSScriptRoot\modules\install_vscode.ps1"
& "$PSScriptRoot\modules\install_vscode_ai_extensions.ps1"
& "$PSScriptRoot\modules\install_github_desktop.ps1"
& "$PSScriptRoot\modules\install_container_engine.ps1" -ContainerEngine $ContainerEngine
& "$PSScriptRoot\modules\install_nodejs.ps1"
& "$PSScriptRoot\modules\install_devcontainer_cli.ps1"
& "$PSScriptRoot\modules\install_python_devenv.ps1"
& "$PSScriptRoot\modules\install_copilot_cli.ps1"
& "$PSScriptRoot\modules\install_oh_my_posh.ps1"
& "$PSScriptRoot\modules\upgrade_winget_packages.ps1"
& "$PSScriptRoot\modules\set_windows_terminal_pwsh.ps1"

Write-Warn "A reboot may be required to finalize WSL/Hyper-V enablement."
Write-Ok "Setup completed successfully."
