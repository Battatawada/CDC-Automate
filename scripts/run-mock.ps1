#Requires -Version 5.1
<#
.SYNOPSIS
  Start CDC practice mock automation via OpenCode Zen CLI.
#>
param(
    [string]$Model = "opencode/deepseek-v4-flash",
    [switch]$Free
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ($Free) { $Model = "opencode/deepseek-v4-flash-free" }

# Turn ON remote debugging Chrome
Write-Host "Starting Chrome with remote debugging..." -ForegroundColor Cyan
& "$PSScriptRoot\start-chrome-debug.ps1"
Start-Sleep -Seconds 3

$Prompt = @"
Read AGENTS.md in this repo — it has the full workflow.

CDC practice mock via scripts/cdc_control.py ONLY (bash, no browser MCP).
Model: $Model (OpenCode Zen).

Chrome remote debugging is ON (port 9222). Run connect first.

1. python scripts/cdc_control.py connect
2. python scripts/cdc_control.py dismiss-popup
3. Loop sections 1-4: read-mcq → solve → answer → next (audit-skipped = 0)
4. Figure questions: screenshot → analyze_figure.py → use vision_analysis → answer
5. Section 5: set-language-python → set-code → compile-run → submit-code → next
6. Submit Test when all sections done
"@

Write-Host "Starting OpenCode Zen ($Model)..." -ForegroundColor Cyan
opencode run --auto -m $Model $Prompt
