# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Build the HorusEye Docker runtime image.

.DESCRIPTION
Builds the Docker image with configurable stage target and tag.

.PARAMETER Tag
Docker image tag (default: edge-vision:latest).

.PARAMETER Target
Dockerfile build target (default: runtime).
#>
[CmdletBinding()]
param(
    [string]$Tag = "edge-vision:latest",
    [string]$Target = "runtime"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\common\common.ps1"
Ensure-Command -Name "docker" -ErrorMessage "Docker CLI is required."

Write-Banner "Docker build pipeline"
Start-ProgressLog -Total 1
Write-ProgressLog "Building image $Tag (target: $Target)"

docker build `
    --file Dockerfile `
    --target $Target `
    --tag $Tag `
    .

Write-Ok "Docker multi-stage image build completed."
