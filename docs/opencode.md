# OpenCode Zen + CLI — Full Automation

**Everything runs through the OpenCode CLI** — no Cursor, Antigravity, or other IDEs.

| Layer | Tool |
|-------|------|
| **Agent** | `opencode` / `opencode run` (OpenCode Zen) |
| **Main model** | `opencode/deepseek-v4-flash` |
| **Vision** | `analyze_figure.py` → local Gemini 2.5 Flash |
| **Browser** | `scripts/cdc_control.py` (bash commands) |

---

## One-time setup

### 1. Connect OpenCode Zen

```powershell
opencode auth login
```

Pick **OpenCode Zen** → paste API key from https://opencode.ai/auth

### 2. Install Python deps

```powershell
cd "d:\Projects\CDC Automate"
pip install -r requirements.txt
pip install -r vision-for-opencode/requirements.txt
playwright install chromium
```

Gemini key for figures: `%APPDATA%\vision-tool\config.json`

### 3. Launch Chrome (logged-in session)

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

Open `https://cdc.vit.ac.in/test?id=...` in that window.

---

## Run a full mock (one command)

```powershell
cd "d:\Projects\CDC Automate"
.\scripts\run-mock.ps1
```

Or manually:

```powershell
opencode run --auto -m opencode/deepseek-v4-flash "Read AGENTS.md and context.md. Run CDC practice mock via scripts/cdc_control.py only. Chrome on port 9222. Figure questions: screenshot then analyze_figure.py. Complete all sections."
```

---

## CLI-only workflow (what OpenCode runs)

OpenCode Zen (DeepSeek) orchestrates. **All browser actions = bash:**

```powershell
python scripts/cdc_control.py connect
python scripts/cdc_control.py dismiss-popup
python scripts/cdc_control.py read-mcq
python scripts/cdc_control.py answer "exact option text"
python scripts/cdc_control.py next
```

### Figure questions (DeepSeek → Gemini → DeepSeek)

```powershell
python scripts/cdc_control.py screenshot -o screenshots/q.png
python scripts/analyze_figure.py screenshots/q.png -q "question text" -o '["A","B","C","D"]'
# DeepSeek reads vision_analysis JSON → answer → next
```

| Step | Who | What |
|------|-----|------|
| 1 | DeepSeek (Zen) | `screenshot` via cdc_control.py |
| 2 | Gemini (local) | `analyze_figure.py` describes image |
| 3 | DeepSeek (Zen) | picks exact option label → `answer` → `next` |

---

## OpenCode CLI reference

| Command | Purpose |
|---------|---------|
| `opencode` | Interactive TUI session |
| `opencode run --auto "prompt"` | Non-interactive, auto-approve bash |
| `opencode run -m opencode/deepseek-v4-flash "..."` | Pick model |
| `opencode models opencode` | List Zen models |
| `/mcp` (in TUI) | Check vision-tool connected |
| `opencode mcp list` | MCP status from CLI |

### Recommended Zen models

| Model | Use |
|-------|-----|
| `opencode/deepseek-v4-flash-free` | **Default** — all sections including coding |
| `opencode/deepseek-v4-flash` | Paid fallback if free limits hit |

Switch in TUI: `/models` or `opencode run -m opencode/deepseek-v4-flash "..."`

---

## Vision MCP (optional)

`vision-tool` MCP is enabled for `analyze_image` inside OpenCode. CLI `analyze_figure.py` is preferred (same Gemini backend, structured JSON).

```
/mcp
✓ vision-tool connected
```

---

## Full session prompt (paste in `opencode run`)

```
CDC practice mock automation — CLI ONLY.

Read AGENTS.md and context.md.

Provider: OpenCode Zen. Model: opencode/deepseek-v4-flash.

Use ONLY python scripts/cdc_control.py for browser (Chrome port 9222).
Do NOT use playwright or chrome-devtools MCP.

Workflow:
1. connect → dismiss-popup
2. Sections 1-4: read-mcq → solve → answer → next (Skipped = 0)
3. Figure questions: screenshot → analyze_figure.py → use vision_analysis → answer
4. Section 5: set-language-python → set-code → compile-run → submit-code → next
5. Submit Test when done
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Zen auth failed | `opencode auth login` → OpenCode Zen |
| `connect` fails | Chrome needs `--remote-debugging-port=9222` |
| Figure analysis fails | Check `%APPDATA%\vision-tool\config.json` GEMINI_API_KEY |
| Bash blocked | `opencode run --auto` or `"permission": {"bash": "allow"}` in opencode.json |
| vision-tool timeout | Restart OpenCode; run `pip install mcp` in vision-for-opencode |
