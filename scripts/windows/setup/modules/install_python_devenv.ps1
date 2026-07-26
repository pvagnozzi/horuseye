# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Ensure-WingetPackage -Id "Python.Python.3.11"
Ensure-WingetPackage -Id "AstralSh.uv"
Write-Ok "Python development environment installed."
