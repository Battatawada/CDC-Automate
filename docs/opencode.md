# OpenCode Zen — Hybrid MCP (Playwright + Vision)

**The AI uses MCP tools directly — no `scripts/` automation.**

| Layer | Tool |
|-------|------|
| **Reasoning** | `opencode/deepseek-v4-flash-free` (Zen) |
| **Browser** | **playwright** MCP (primary) |
| **Figures (last)** | **vision-tool** MCP → Gemini |

---

## Session order

```
Phase 1  Text MCQs      playwright snapshot → DeepSeek solves → skip visuals
Phase 2  Coding (sec 5) playwright → Python 3.8 → all testcases pass
Phase 3  Visual MCQs    playwright screenshot → analyze_image (Gemini) → DeepSeek → click
Phase 4  Submit Test    only when Skipped = 0 everywhere
```

---

## Quick start

```powershell
cd "d:\Projects\CDC Automate"
opencode auth login
.\scripts\run-mock.ps1
```

Or manually:

```powershell
opencode run --auto -m opencode/deepseek-v4-flash-free "Read AGENTS.md, run CDC mock: text MCQs first, coding second, Gemini visuals last. MCP only."
```

---

## Vision models (Phase 3 only)

| Model | Use |
|-------|-----|
| **`gemini-3.5-flash`** | Default — reliable on your key |
| `gemini-3.1-flash-lite` | Cheapest / lowest token use if rate-limited |
| `gemini-flash-latest` | Fallback |

```
analyze_image(path="screenshots/q.png", prompt="...", model="gemini-3.5-flash")
```

Do **not** use Gemini during Phase 1. Vision runs **after** text MCQs and coding.

---

## MCP checklist

```
/mcp
✓ playwright connected
✓ chrome-devtools connected (optional)
✓ vision-tool connected
```

---

## Setup (once)

```powershell
npm install -g @playwright/mcp   # optional; npx works too
pip install mcp
pip install -r vision-for-opencode/requirements.txt
```

Gemini key: `%APPDATA%\vision-tool\config.json`

Optional logged-in Chrome:

```powershell
.\scripts\start-chrome-debug.ps1
```
