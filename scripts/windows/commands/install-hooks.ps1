# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Install repository Git hooks from .githooks.

.DESCRIPTION
Configures core.hooksPath and enables executable hook scripts.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
$repoRoot = Get-RepoRootFromScript -ScriptRoot $PSScriptRoot -LevelsUp 3

Ensure-Command -Name "git" -ErrorMessage "Git CLI is required."
Write-Banner "Git hooks setup"
Start-ProgressLog -Total 1
Write-ProgressLog "Setting core.hooksPath to .githooks"
git -C $repoRoot config core.hooksPath .githooks
Write-Ok "Git hooks installed from .githooks."
