# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Ensure-Command {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$ErrorMessage
    )
    if (Get-Command $Name -ErrorAction SilentlyContinue) {
        return
    }
    throw $ErrorMessage
}

function Get-RepoRootFromScript {
    param(
        [Parameter(Mandatory = $true)][string]$ScriptRoot,
        [Parameter(Mandatory = $true)][int]$LevelsUp
    )
    $path = $ScriptRoot
    for ($i = 0; $i -lt $LevelsUp; $i++) {
        $path = Join-Path $path ".."
    }
    return (Resolve-Path $path)
}

function Test-InteractiveSession {
    return [Environment]::UserInteractive -and ($Host.Name -notmatch "ServerRemoteHost")
}

function Read-Choice {
    param(
        [Parameter(Mandatory = $true)][string]$Prompt,
        [Parameter(Mandatory = $true)][string[]]$Options
    )
    if ($Options.Count -eq 0) {
        throw "Read-Choice requires at least one option."
    }

    while ($true) {
        Write-Host $Prompt -ForegroundColor White
        for ($i = 0; $i -lt $Options.Count; $i++) {
            Write-Host "  $($i + 1)) $($Options[$i])" -ForegroundColor Gray
        }

        $raw = Read-Host "Select an option [1-$($Options.Count)]"
        if ($raw -match "^\d+$") {
            $selected = [int]$raw
            if ($selected -ge 1 -and $selected -le $Options.Count) {
                return $Options[$selected - 1]
            }
        }
        Write-Warn "Invalid selection. Please try again."
    }
}

function Read-Value {
    param(
        [Parameter(Mandatory = $true)][string]$Prompt,
        [string]$DefaultValue = ""
    )
    if ([string]::IsNullOrWhiteSpace($DefaultValue)) {
        return (Read-Host $Prompt)
    }
    $value = Read-Host "$Prompt [$DefaultValue]"
    if ([string]::IsNullOrWhiteSpace($value)) {
        return $DefaultValue
    }
    return $value
}
