# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("docker", "podman")]
    [string]$ContainerEngine
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

if ($ContainerEngine -eq "docker") {
    Ensure-WingetPackage -Id "Docker.DockerDesktop"
}
else {
    Ensure-WingetPackage -Id "RedHat.Podman-Desktop"
}
