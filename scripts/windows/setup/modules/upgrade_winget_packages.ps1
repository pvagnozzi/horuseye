# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Write-Step "Upgrading installed packages with winget..."
winget upgrade --all --silent --accept-source-agreements --accept-package-agreements
Write-Ok "winget packages upgraded."
