# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Trigger cross-platform release pipeline from a Windows host.

.DESCRIPTION
Dispatches the GitHub Actions release workflow with selected targets from an
ephemeral Docker container. If no arguments are provided in an interactive
session, the script asks for targets, ref, and workflow.

.PARAMETER Targets
Comma-separated targets: all,windows,linux,macos.

.PARAMETER Ref
Git reference (branch/tag/SHA). Empty uses default branch.

.PARAMETER Workflow
Workflow filename (default: release-on-pr-close.yml).

.PARAMETER Interactive
Enable interactive prompt mode.
#>
[CmdletBinding()]
param(
    [string]$Targets = "all",
    [string]$Ref = "",
    [string]$Workflow = "release-on-pr-close.yml",
    [switch]$Interactive
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
$repoRoot = Get-RepoRootFromScript -ScriptRoot $PSScriptRoot -LevelsUp 3

if ((-not $PSBoundParameters.ContainsKey("Targets")) -and
    (-not $PSBoundParameters.ContainsKey("Ref")) -and
    (-not $PSBoundParameters.ContainsKey("Workflow")) -and
    (Test-InteractiveSession)) {
    $Interactive = $true
}

if ($Interactive) {
    Write-Banner "Release workflow dispatch"
    $Targets = Read-Value -Prompt "Release targets (all|windows|linux|macos[,..])" -DefaultValue $Targets
    $Ref = Read-Value -Prompt "Git reference (optional)" -DefaultValue $Ref
    $Workflow = Read-Value -Prompt "Workflow filename" -DefaultValue $Workflow
}

Ensure-Command -Name "docker" -ErrorMessage "Docker CLI is required."
if ([string]::IsNullOrWhiteSpace($env:GH_TOKEN) -and [string]::IsNullOrWhiteSpace($env:GITHUB_TOKEN)) {
    throw "Set GH_TOKEN or GITHUB_TOKEN in your environment before dispatching a release."
}

$containerScript = @'
set -euo pipefail
if [ -n "${REF:-}" ]; then
  gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}" --ref "${REF}"
else
  gh workflow run "${WORKFLOW}" -f "targets=${TARGETS}"
fi
'@

$dockerArgs = @(
    "run", "--rm",
    "--volume", "${repoRoot}:/repo:ro",
    "--workdir", "/repo",
    "--env", "GH_TOKEN=$($env:GH_TOKEN)",
    "--env", "GITHUB_TOKEN=$($env:GITHUB_TOKEN)",
    "--env", "TARGETS=$Targets",
    "--env", "REF=$Ref",
    "--env", "WORKFLOW=$Workflow",
    "--entrypoint", "sh",
    "ghcr.io/cli/cli:latest",
    "-lc", $containerScript
)

Write-Banner "Release workflow dispatch"
Start-ProgressLog -Total 2
Write-ProgressLog "Dispatching workflow '$Workflow' with targets '$Targets'"
& docker @dockerArgs
if ($LASTEXITCODE -ne 0) {
    throw "Release workflow dispatch failed with exit code $LASTEXITCODE."
}
Write-ProgressLog "Workflow accepted by GitHub Actions"
Write-Ok "Release workflow dispatched successfully."
