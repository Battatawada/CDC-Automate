#Requires -Version 5.1
param(
    [string]$Model = "opencode/deepseek-v4-flash-free",
    [switch]$DebugChrome
)

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ($DebugChrome) {
    Write-Host "Starting Chrome with remote debugging (port 9222)..." -ForegroundColor Cyan
    & "$PSScriptRoot\start-chrome-debug.ps1"
    Start-Sleep -Seconds 3
}

$Prompt = @"
Read AGENTS.md. YOU solve the CDC practice mock. NO scripts from scripts/ folder.

Model: $Model (OpenCode Zen / DeepSeek).

MCP only — do NOT run cdc_control.py, analyze_figure.py, or vision_proxy.py.

STRICT SESSION ORDER:

PHASE 1 — TEXT MCQs (playwright + DeepSeek):
- Navigate to cdc.vit.ac.in/test, dismiss Okay popup
- Sections 1-4: snapshot each question with playwright
- Text-only questions: solve with AI, click answer, Next
- Visual/figure questions (graphs, charts, dice, patterns, images): SKIP — do NOT use vision yet
- Use question grid to cover every question in each section

PHASE 2 — CODING (playwright + DeepSeek):
- Section 5: select Python (3.8), write code via evaluate, Compile & Run
- Submit Code until ALL testcases pass (e.g. 6/6)
- Then Next

PHASE 3 — VISUAL MCQs LAST (playwright + vision-tool Gemini):
- Only after Phase 1 text and Phase 2 coding are done
- Return to every skipped visual question via question grid
- playwright screenshot → vision-tool analyze_image with model=gemini-3.5-flash (fallback: gemini-3.1-flash-lite)
- DeepSeek reads Gemini output, picks answer, playwright clicks

PHASE 4 — Submit Test when Skipped = 0 in every section.
"@

Write-Host "Starting OpenCode ($Model)..." -ForegroundColor Cyan
opencode run --auto -m $Model $Prompt
