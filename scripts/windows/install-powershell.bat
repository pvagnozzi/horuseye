@echo off
REM Copyright (c) Piergiorgio Vagnozzi
REM Licensed under the MIT License.

setlocal enabledelayedexpansion

echo.
echo ============================================
echo  🚀 HorusEye - PowerShell Installer (Win)
echo ============================================
echo.

where pwsh >nul 2>&1
if %errorlevel%==0 (
  echo ✅ PowerShell (pwsh) is already installed.
  goto :eof
)

where winget >nul 2>&1
if not %errorlevel%==0 (
  echo ❌ winget is required. Install App Installer from Microsoft Store first.
  exit /b 1
)

echo ℹ️  Requesting administrator privileges...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "Start-Process -FilePath 'winget' -ArgumentList 'install --id Microsoft.PowerShell -e --silent --accept-source-agreements --accept-package-agreements' -Verb RunAs -Wait"

if %errorlevel%==0 (
  echo ✅ PowerShell installed successfully.
) else (
  echo ❌ PowerShell installation failed.
  exit /b 1
)
