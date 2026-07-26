# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Ensure-WingetPackage -Id "OpenJS.NodeJS.LTS"
Write-Ok "Node.js and npm installed."
