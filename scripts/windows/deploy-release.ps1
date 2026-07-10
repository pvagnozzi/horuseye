# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Trigger cross-platform release pipeline (windows, linux, macos) from Windows host.

.DESCRIPTION
Dispatches GitHub Actions release workflow with selected targets.
Default target set is all platforms.

.PARAMETER Targets
Comma-separated targets: all,windows,linux,macos.

.PARAMETER Ref
Git reference (branch/tag/SHA). Empty uses default branch.

.PARAMETER Workflow
Workflow filename (default: release-on-pr-close.yml).

.EXAMPLE
.\scripts\windows\deploy-release.ps1 -Targets all -Ref main
#>
[CmdletBinding()]
param(
    [string]$Targets = "all",
    [string]$Ref = "",
    [string]$Workflow = "release-on-pr-close.yml"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Push-Location $repoRoot
try {
    uv run python scripts\release\release_orchestrator.py `
        --targets $Targets `
        --ref $Ref `
        --workflow $Workflow
}
finally {
    Pop-Location
}

