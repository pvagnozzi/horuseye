# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Trigger cross-platform release pipeline (windows, linux, macos) from Windows host.

.DESCRIPTION
Dispatches GitHub Actions release workflow with selected targets from an ephemeral Docker container.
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

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI is required."
}

$containerScript = @'
set -euo pipefail
if [ -z "${GH_TOKEN:-}" ] && [ -z "${GITHUB_TOKEN:-}" ]; then
  echo "ERROR: set GH_TOKEN or GITHUB_TOKEN in host environment before running this script." >&2
  exit 2
fi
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

& docker @dockerArgs
if ($LASTEXITCODE -ne 0) {
    throw "Release workflow dispatch failed with exit code $LASTEXITCODE."
}
