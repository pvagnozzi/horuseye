# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Run tests inside an ephemeral Docker container.

.DESCRIPTION
Executes pytest in Docker with the repository mounted read-only.
No host artifacts are created.

.EXAMPLE
.\scripts\windows\commands\run-tests.ps1
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
$repoRoot = Get-RepoRootFromScript -ScriptRoot $PSScriptRoot -LevelsUp 3

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Docker CLI is required."
}

$containerScript = @'
set -euo pipefail
apt-get update >/dev/null
apt-get install -y --no-install-recommends curl >/dev/null
rm -rf /var/lib/apt/lists/*
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
export PATH="$HOME/.local/bin:$PATH"
mkdir -p /workspace
cp -a /repo/. /workspace
cd /workspace
uv sync --extra dev
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 uv run pytest
'@

docker run --rm `
    --volume "${repoRoot}:/repo:ro" `
    --workdir / `
    --entrypoint bash `
    python:3.11-slim `
    -lc $containerScript
