# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.
<#
.SYNOPSIS
Build a self-contained Windows setup bundle from PyInstaller binary.

.DESCRIPTION
Creates a setup package directory with install script and bundles it as zip artifact.

.PARAMETER BinaryPath
Path to PyInstaller executable artifact.

.PARAMETER Version
Release version used in output file naming.

.PARAMETER OutputDir
Destination directory for generated installer bundle.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$BinaryPath,
    [Parameter(Mandatory = $true)]
    [string]$Version,
    [Parameter(Mandatory = $true)]
    [string]$OutputDir
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path $BinaryPath)) {
    throw "Binary path not found: $BinaryPath"
}

$bundleRoot = Join-Path $OutputDir "edge-vision-setup-windows"
New-Item -ItemType Directory -Force -Path $bundleRoot | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $bundleRoot "bin") | Out-Null

Copy-Item $BinaryPath (Join-Path $bundleRoot "bin\edge-vision.exe") -Force

$installScript = @"
`$ErrorActionPreference = "Stop"
`$targetDir = Join-Path `$env:ProgramFiles "EdgeVision"
New-Item -ItemType Directory -Force -Path `$targetDir | Out-Null
Copy-Item -Recurse -Force (Join-Path `$PSScriptRoot "bin\*") `$targetDir
Write-Host "Edge Vision installed in `$targetDir"
"@

$installScriptPath = Join-Path $bundleRoot "setup.ps1"
Set-Content -Path $installScriptPath -Value $installScript -Encoding UTF8

$zipPath = Join-Path $OutputDir ("edge-vision-setup-windows-v{0}.zip" -f $Version)
if (Test-Path $zipPath) {
    Remove-Item -Force $zipPath
}
Compress-Archive -Path (Join-Path $bundleRoot "*") -DestinationPath $zipPath
Write-Host "Installer bundle created: $zipPath"

