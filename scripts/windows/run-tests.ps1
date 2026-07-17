# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Run tests inside devcontainer and generate reports.

.DESCRIPTION
Executes pytest in the devcontainer and writes reports under reports\tests:
- junit.xml
- coverage.xml
- pytest.log

.EXAMPLE
.\scripts\windows\run-tests.ps1
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$reportsDir = Join-Path $repoRoot "reports\tests"

if (-not (Get-Command devcontainer -ErrorAction SilentlyContinue)) {
    throw "devcontainer CLI is required. Install with: npm install -g @devcontainers/cli"
}

New-Item -Path $reportsDir -ItemType Directory -Force | Out-Null

Push-Location $repoRoot
try {
    devcontainer up --workspace-folder $repoRoot | Out-Null
    devcontainer exec --workspace-folder $repoRoot bash -lc @'
set -euo pipefail
mkdir -p reports/tests
uv run pytest \
  --junitxml=reports/tests/junit.xml \
  --cov=src/edge_vision \
  --cov-report=xml:reports/tests/coverage.xml \
  --cov-report=term-missing \
  2>&1 | tee reports/tests/pytest.log
'@
}
finally {
    Pop-Location
}
