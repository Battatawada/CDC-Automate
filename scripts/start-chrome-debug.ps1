#Requires -Version 5.1
<#
.SYNOPSIS
  Launch Chrome with remote debugging ON (port 9222).
  Close all Chrome windows first, then opens fresh debug Chrome.
#>
param(
    [int]$Port = 9222,
    [string]$Url = "https://cdc.vit.ac.in"
)

$ChromePaths = @(
    "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "${env:LocalAppData}\Google\Chrome\Application\chrome.exe"
)

$Chrome = $ChromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Chrome) {
    Write-Error "Chrome not found. Install Google Chrome."
    exit 1
}

Write-Host "Closing existing Chrome..." -ForegroundColor Yellow
Get-Process chrome -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

$ProfileDir = Join-Path (Split-Path -Parent $PSScriptRoot) ".browser-profile-debug"

Write-Host "Starting Chrome with remote debugging on port $Port..." -ForegroundColor Green
Write-Host "Profile: $ProfileDir" -ForegroundColor DarkGray

Start-Process -FilePath $Chrome -ArgumentList @(
    "--remote-debugging-port=$Port",
    "--user-data-dir=`"$ProfileDir`"",
    $Url
)

Write-Host ""
Write-Host "Chrome is ON with remote debugging." -ForegroundColor Cyan
Write-Host "  CDP: http://127.0.0.1:$Port" -ForegroundColor Cyan
Write-Host "  Log in to cdc.vit.ac.in and open your test tab." -ForegroundColor Cyan
Write-Host ""
Write-Host "Then run:" -ForegroundColor White
Write-Host "  python scripts/cdc_control.py connect" -ForegroundColor Yellow
