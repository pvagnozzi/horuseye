# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. "$PSScriptRoot\..\..\common\common.ps1"

Ensure-WindowsFeature -FeatureName "Microsoft-Windows-Subsystem-Linux"
Ensure-WindowsFeature -FeatureName "VirtualMachinePlatform"
Ensure-WindowsFeature -FeatureName "Microsoft-Hyper-V-All"
