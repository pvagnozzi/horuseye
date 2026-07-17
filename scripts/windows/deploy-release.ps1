# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Trigger cross-platform release pipeline (windows, linux, macos) from Windows host.

.DESCRIPTION
Dispatches GitHub Actions release workflow with selected targets from inside devcontainer.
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
    if (-not (Get-Command devcontainer -ErrorAction SilentlyContinue)) {
        throw "devcontainer CLI is required. Install with: npm install -g @devcontainers/cli"
    }

    devcontainer up --workspace-folder $repoRoot | Out-Null

    $arguments = @(
        "exec",
        "--workspace-folder", "$repoRoot",
        "uv", "run", "python", "scripts/python/release_orchestrator.py",
        "--targets", $Targets,
        "--workflow", $Workflow
    )
    if (-not [string]::IsNullOrWhiteSpace($Ref)) {
        $arguments += @("--ref", $Ref)
    }

    & devcontainer @arguments
}
finally {
    Pop-Location
}
