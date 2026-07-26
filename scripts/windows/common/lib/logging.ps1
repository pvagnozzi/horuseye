# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$script:HeProgressCurrent = 0
$script:HeProgressTotal = 0

function Write-Banner {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "🚀 $Message" -ForegroundColor Magenta
}

function Write-Info {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Cyan
}

function Write-Step {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Info -Message $Message
}

function Write-Ok {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Warn {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Write-Err {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Start-ProgressLog {
    param([int]$Total = 0)
    $script:HeProgressCurrent = 0
    $script:HeProgressTotal = $Total
}

function Write-ProgressLog {
    param([Parameter(Mandatory = $true)][string]$Message)
    $script:HeProgressCurrent += 1
    if ($script:HeProgressTotal -gt 0) {
        Write-Info -Message "[$($script:HeProgressCurrent)/$($script:HeProgressTotal)] $Message"
        return
    }
    Write-Info -Message "[$($script:HeProgressCurrent)] $Message"
}
