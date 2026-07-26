# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Install the minimum Python + uv toolchain required by sync-venv.

.DESCRIPTION
This script reuses setup modules already used by setup_devenv and requests elevation
when required. It does not duplicate installation logic.

.EXAMPLE
.\scripts\windows\setup\bootstrap_uv_toolchain.ps1
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"

Write-Banner "Windows uv toolchain bootstrap"
Ensure-Admin -ScriptPath $PSCommandPath
Ensure-Winget
Start-ProgressLog -Total 1
Write-ProgressLog "Installing Python + uv via existing setup module"
& "$PSScriptRoot\modules\install_python_devenv.ps1"
Write-Ok "uv toolchain bootstrap completed."
