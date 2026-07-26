# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

$settingsPath = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json"
if (-not (Test-Path $settingsPath)) {
    Write-Warn "Windows Terminal settings not found. Skipping default profile update."
    exit 0
}

try {
    $json = Get-Content -Path $settingsPath -Raw | ConvertFrom-Json
    $pwshProfile = $json.profiles.list | Where-Object {
        $_.commandline -match '(?i)pwsh(\.exe)?'
    } | Select-Object -First 1

    if (-not $pwshProfile) {
        Write-Warn "No pwsh profile found in Windows Terminal settings."
        exit 0
    }

    if ($json.defaultProfile -eq $pwshProfile.guid) {
        Write-Ok "Windows Terminal default profile already set to pwsh."
        exit 0
    }

    $json.defaultProfile = $pwshProfile.guid
    $json | ConvertTo-Json -Depth 20 | Set-Content -Path $settingsPath -Encoding UTF8
    Write-Ok "Windows Terminal default profile set to pwsh."
}
catch {
    Write-Warn "Could not update Windows Terminal settings automatically: $($_.Exception.Message)"
}
