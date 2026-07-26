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
- install_pycharm.ps1
- upgrade_winget_packages.ps1
- set_windows_terminal_pwsh.ps1

.PARAMETER ContainerEngine
Container engine to install. Allowed values: docker, podman. Default: podman.

.PARAMETER Interactive
Enable interactive mode to prompt missing values.

.PARAMETER NoPyCharm
Skip PyCharm installation. By default PyCharm is installed.

.EXAMPLE
.\scripts\windows\setup\setup_devenv.ps1

.EXAMPLE
.\scripts\windows\setup\setup_devenv.ps1 -Interactive
#>
[CmdletBinding()]
param(
    [ValidateSet("docker", "podman")]
    [string]$ContainerEngine = "podman",
    [switch]$Interactive,
    [switch]$NoPyCharm
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"

if ((-not $PSBoundParameters.ContainsKey("ContainerEngine") -and -not $PSBoundParameters.ContainsKey("Interactive")) -and (Test-InteractiveSession)) {
    $Interactive = $true
}

if ($Interactive) {
    Write-Banner "Windows development environment setup"
    $ContainerEngine = Read-Choice -Prompt "Select container engine" -Options @("podman", "docker")
}

Write-Banner "HorusEye Windows Dev Environment Setup"
$forwardedArguments = @("-ContainerEngine", $ContainerEngine)
if ($NoPyCharm) {
    $forwardedArguments += "-NoPyCharm"
}
Ensure-Admin -ScriptPath $PSCommandPath -ForwardedArguments $forwardedArguments
Ensure-Winget
Start-ProgressLog -Total 17

Write-ProgressLog "Enabling Windows virtualization features"
& "$PSScriptRoot\modules\enable_windows_virtualization.ps1"
Write-ProgressLog "Installing Chocolatey"
& "$PSScriptRoot\modules\install_chocolatey.ps1"
Write-ProgressLog "Installing Scoop"
& "$PSScriptRoot\modules\install_scoop.ps1"
Write-ProgressLog "Installing WSL Ubuntu"
& "$PSScriptRoot\modules\install_wsl_ubuntu.ps1"
Write-ProgressLog "Installing Homebrew bridge"
& "$PSScriptRoot\modules\install_homebrew.ps1"
Write-ProgressLog "Installing Visual Studio Code"
& "$PSScriptRoot\modules\install_vscode.ps1"
Write-ProgressLog "Installing Visual Studio Code AI extensions"
& "$PSScriptRoot\modules\install_vscode_ai_extensions.ps1"
Write-ProgressLog "Installing GitHub Desktop"
& "$PSScriptRoot\modules\install_github_desktop.ps1"
Write-ProgressLog "Installing container engine: $ContainerEngine"
& "$PSScriptRoot\modules\install_container_engine.ps1" -ContainerEngine $ContainerEngine
Write-ProgressLog "Installing Node.js"
& "$PSScriptRoot\modules\install_nodejs.ps1"
Write-ProgressLog "Installing Dev Container CLI"
& "$PSScriptRoot\modules\install_devcontainer_cli.ps1"
Write-ProgressLog "Installing Python + uv toolchain"
& "$PSScriptRoot\modules\install_python_devenv.ps1"
Write-ProgressLog "Installing GitHub Copilot CLI"
& "$PSScriptRoot\modules\install_copilot_cli.ps1"
Write-ProgressLog "Installing Oh My Posh"
& "$PSScriptRoot\modules\install_oh_my_posh.ps1"
if (-not $NoPyCharm) {
    Write-ProgressLog "Installing PyCharm"
    & "$PSScriptRoot\modules\install_pycharm.ps1"
}
else {
    Write-ProgressLog "Skipping PyCharm installation (-NoPyCharm)"
}
Write-ProgressLog "Upgrading winget packages"
& "$PSScriptRoot\modules\upgrade_winget_packages.ps1"
Write-ProgressLog "Configuring Windows Terminal default shell"
& "$PSScriptRoot\modules\set_windows_terminal_pwsh.ps1"

Write-Warn "A reboot may be required to finalize WSL/Hyper-V enablement."
Write-Ok "Setup completed successfully."
