# Full Setup Guide — CDC Automate

Complete step-by-step instructions to run CDC practice mocks with an **AI agent** (recommended: Cursor).

---

## What you need

| Requirement | Notes |
|-------------|-------|
| **Windows 10/11** | Tested on Windows; macOS/Linux work with CLI fallback |
| **Google Chrome** | For the CDC portal and browser MCP |
| **VIT CDC account** | Login at [cdc.vit.ac.in](https://cdc.vit.ac.in) |
| **Cursor** (recommended) | Built-in `cursor-ide-browser` MCP — no extra browser setup |
| **Python 3.10+** | Only needed for CLI fallback or figure-analysis helper |
| **Git** | To clone this repo |

---

## Step 1 — Clone the repo

```powershell
git clone https://github.com/Battatawada/CDC-Automate.git
cd CDC-Automate
```

Open the folder in **Cursor**: `File → Open Folder → CDC-Automate`.

---

## Step 2 — Cursor setup (primary method)

### 2a. Verify browser MCP

Cursor includes **cursor-ide-browser** by default. No MCP config file is required.

To confirm: open Cursor Settings → MCP — you should see browser tools available to the agent.

### 2b. Project rules (automatic)

The file `.cursor/rules/cdc-vit-test.mdc` is loaded automatically. It tells the agent to:

- Read `AGENTS.md` and `context.md`
- Use browser MCP (not scripts) as the primary method
- Solve every question with its own reasoning

### 2c. Optional — Playwright MCP

Only if you prefer Playwright over the built-in browser tools. Copy the example config:

```powershell
# Optional: merge into your global Cursor MCP config
# See mcp-configs/cursor.mcp.json
```

---

## Step 3 — Log in and open a practice test

1. Open **Chrome** (normal window, not incognito).
2. Go to [https://cdc.vit.ac.in](https://cdc.vit.ac.in) and log in.
3. Start a **practice mock** — URL looks like:
   ```
   https://cdc.vit.ac.in/test?id=...
   ```
4. **Keep this tab open.** Do not switch tabs during the test (proctoring tracks tab switches).

---

## Step 4 — Run the AI agent

In Cursor chat, send:

```
Complete this CDC practice test. Read AGENTS.md and context.md first.
```

The agent will:

1. Find your test tab via `browser_tabs`
2. Lock the tab and dismiss the proctoring **Okay** popup
3. Work through sections 1–4 (MCQs): read → solve → click answer → Next
4. Handle figure questions via screenshot + built-in vision
5. Complete section 5 (coding): Python 3.8 → Compile & Run → Submit Code
6. Click **Submit Test** when all sections are done

**You do not need to run any scripts for this workflow.**

---

## Step 5 — Verify progress (optional)

Watch the left question grid in the test UI:

- **Skipped** should stay at **0** per section before moving on
- Coding section: all sample + hidden tests must pass before Next

---

## Optional — CLI fallback setup

Use this only if your IDE has **no** browser MCP (OpenCode, Antigravity terminal-only, etc.).

### Install Python dependencies

```powershell
cd CDC-Automate
pip install -r requirements.txt
playwright install chromium
```

### Start Chrome with remote debugging

```powershell
.\scripts\start-chrome-debug.ps1
```

This opens Chrome on CDP port `9222` with a saved profile (login persists in `.browser-profile-debug/`).

Log in and open your test tab in that Chrome window, then:

```powershell
python scripts/cdc_control.py connect
python scripts/cdc_control.py dismiss-popup
python scripts/cdc_control.py read-mcq
```

The agent still **solves** questions — scripts only read the page and click buttons.

### CLI command reference

| Command | Purpose |
|---------|---------|
| `connect` | Attach to CDC test tab |
| `dismiss-popup` | Click proctoring Okay |
| `read-mcq` | Get question + options as JSON |
| `answer "text"` | Click exact option label |
| `next` | Go to next question |
| `audit-skipped` | Check Skipped count (must be 0) |
| `set-language-python` | Switch coding editor to Python 3.8 |
| `set-code --file sol.py` | Paste code into Ace editor |
| `compile-run` | Run sample test cases |
| `submit-code` | Submit for hidden tests |
| `screenshot -o q.png` | Capture figure MCQ |

---

## Optional — Gemini vision for figure MCQs

If the agent's built-in vision struggles with complex charts/diagrams, use the Gemini helper script.

### 1. Get a Gemini API key

Create one at [Google AI Studio](https://aistudio.google.com/apikey).

### 2. Configure the key

**Option A** — project config:

```powershell
copy vision-for-opencode\config.json.example vision-for-opencode\config.json
# Edit config.json and set GEMINI_API_KEY
```

**Option B** — global vision-tool config:

```
%APPDATA%\vision-tool\config.json
```

```json
{
  "GEMINI_API_KEY": "your-key-here"
}
```

### 3. Install vision dependencies

```powershell
pip install -r vision-for-opencode/requirements.txt
```

### 4. Usage (agent or manual)

```powershell
python scripts/cdc_control.py screenshot -o screenshots/q.png
python scripts/analyze_figure.py screenshots/q.png -q "Question text" -o '["opt1","opt2","opt3","opt4"]'
```

Default model: `gemini-3.5-flash` (via `scripts/gemini_vision.py`).

The agent reads `vision_analysis` from the JSON output and picks the answer itself.

---

## Optional — OpenCode Zen

For [OpenCode](https://opencode.ai) users:

```powershell
# Install OpenCode CLI, then:
opencode auth login   # choose OpenCode Zen

# Interactive
opencode

# One-shot (agent reads AGENTS.md)
opencode run --auto -m opencode/deepseek-v4-flash-free "Read AGENTS.md. Complete CDC practice mock."
```

See [docs/opencode.md](opencode.md) for MCP and model details.

---

## Optional — Antigravity

1. Open project in Antigravity — it reads `AGENTS.md` automatically.
2. Use built-in Chrome tools **or** CLI fallback (see above).
3. Antigravity-specific notes: [docs/antigravity.md](antigravity.md).

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Agent can't see the test tab | Open `cdc.vit.ac.in/test?id=...` in Chrome first |
| Proctoring popup blocks progress | Agent should click **Okay** — or run `dismiss-popup` (CLI) |
| `Compilation failed` on coding | Language is still **C** — switch to **Python (3.8)** first |
| Hidden tests fail | Use `print(value, end='')` — no trailing newline |
| Wrong MCQ answer clicked | Option text must match the label **exactly** (case-sensitive) |
| Tab switch warning | Stay on the test tab; don't automate other tabs |
| `connect` fails (CLI) | Run `.\scripts\start-chrome-debug.ps1` first |
| Gemini 404 on figure analysis | Use default `gemini-3.5-flash`; don't use `gemini-2.5-flash` |
| `GEMINI_API_KEY not found` | Set key in `config.json` or `%APPDATA%\vision-tool\config.json` |

---

## File reference

| File | Purpose |
|------|---------|
| `README.md` | Project overview |
| `AGENTS.md` | **Agent instructions — read first** |
| `context.md` | UI layout, CDP snippets, coding templates |
| `docs/setup.md` | This guide |
| `docs/ide-setup.md` | Per-IDE browser control methods |
| `.cursor/rules/cdc-vit-test.mdc` | Cursor auto-loaded rule |
| `scripts/cdc_control.py` | CLI browser driver (fallback) |
| `scripts/gemini_vision.py` | Direct Gemini API for figure MCQs |
| `scripts/analyze_figure.py` | Figure MCQ → JSON for agent |

---

## Quick checklist

- [ ] Cloned repo and opened in Cursor
- [ ] Logged into cdc.vit.ac.in in Chrome
- [ ] Practice test tab open (`/test?id=...`)
- [ ] Asked agent: *"Complete this CDC practice test. Read AGENTS.md first."*
- [ ] Skipped = 0 on every section
- [ ] Coding: Python 3.8, all tests pass
- [ ] Submit Test clicked only when all 5 sections done
