# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$commonRoot = Split-Path -Parent $PSCommandPath
. "$commonRoot\lib\logging.ps1"
. "$commonRoot\lib\runtime.ps1"
. "$commonRoot\lib\privilege.ps1"
. "$commonRoot\lib\packages.ps1"
