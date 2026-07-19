# IDE Setup — Browser Control for CDC Tests

This guide lets **any AI IDE** automate CDC VIT tests the same way.

## Prerequisites

1. Log into `cdc.vit.ac.in` in Chrome or Edge (normal browser, not incognito)
2. Open the test tab: `https://cdc.vit.ac.in/test?id=...`
3. Choose a control method below

---

## Method 1: CLI (works everywhere)

Best fallback when your IDE has no browser MCP. Any agent with terminal access can run these commands.

### One-time setup

```bash
cd "d:\Projects\CDC Automate"
pip install -r requirements.txt
playwright install chromium
```

### Launch Chrome with remote debugging

**Windows (PowerShell):**

```powershell
# Close all Chrome windows first, then:
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

**Edge:**

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222
```

Open your CDC test in that browser window, then from your AI IDE:

```bash
python scripts/cdc_control.py connect
python scripts/cdc_control.py read-mcq
```

### CLI commands

| Command | Purpose |
|---------|---------|
| `connect` | Attach to CDC test tab via CDP |
| `dismiss-popup` | Click proctoring "Okay" |
| `read-mcq` | JSON: question, options, section |
| `answer "text"` | Click exact label text |
| `next` / `prev` | Navigate questions |
| `set-language-python` | Switch from C to Python (3.8) |
| `set-code --file sol.py` | Write code to Ace editor |
| `compile-run` | Run samples |
| `submit-code` | Submit for hidden tests |
| `audit-skipped` | Check Skipped X/Y count |
| `screenshot -o q.png` | Capture visual questions |

---

## Method 2: Cursor

1. Ensure **cursor-ide-browser** MCP is enabled (built into Cursor)
2. Agent reads `AGENTS.md` + `context.md`
3. Uses `browser_tabs`, `browser_lock`, `browser_cdp`, `browser_click`

Cursor-specific rule: `.cursor/rules/cdc-vit-test.mdc` (points to `AGENTS.md`).

---

## Method 3: Antigravity

Antigravity reads **`AGENTS.md`** automatically (v1.20.3+). Optional Antigravity-specific rules in `.agent/rules/`.

**Option A — Chrome integration:** Use Antigravity's built-in Chrome/browser tools on the open test tab.

**Option B — CLI:** Same as Method 1. Antigravity agents can run shell commands.

**Option C — MCP:** Add Playwright MCP (see Method 5).

If you use both `AGENTS.md` and `GEMINI.md`, put shared rules in `AGENTS.md` and Antigravity-only overrides in `GEMINI.md`.

---

## Method 4: Claude Code / Windsurf / Copilot

These tools read **`AGENTS.md`** at project root.

- **Claude Code:** `CLAUDE.md` can `@import` AGENTS.md if you prefer; otherwise AGENTS.md alone is enough
- **Windsurf:** Reads AGENTS.md via Cascade rules
- **GitHub Copilot:** Reads AGENTS.md in supported workspaces

For browser control, use the **CLI** (Method 1) or configure **Playwright MCP** (Method 5).

---

## Method 5: Playwright MCP (any MCP-capable IDE)

Playwright MCP is supported by Cursor, Claude Desktop, and other MCP hosts.

### Cursor (`~/.cursor/mcp.json` or project `.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

### Antigravity

Check Settings → MCP → Add server with the same `npx @playwright/mcp` command.

Use `browser_evaluate` with the JS snippets from `context.md` for Ace editor and MCQ extraction.

---

## Method 6: Connect Playwright CLI to existing browser

The CLI uses CDP port `9222` by default. Custom port:

```bash
python scripts/cdc_control.py --cdp http://127.0.0.1:9333 connect
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `connect` finds no CDC tab | Open test URL in the debug Chrome window |
| `connect` fails entirely | Chrome not started with `--remote-debugging-port=9222` |
| Compilation failed (coding) | Run `set-language-python` first |
| Wrong answer selected | Option text must match label exactly (case-sensitive) |
| Tab switch warning | Do not automate tab switching; work in the test tab only |

---

## File map

| File | Purpose |
|------|---------|
| `AGENTS.md` | Cross-IDE agent rules (read first) |
| `context.md` | Platform UI, CDP snippets, coding templates |
| `scripts/cdc_control.py` | Universal CLI browser driver |
| `.cursor/rules/` | Cursor-specific pointer to AGENTS.md |
| `.agent/rules/` | Antigravity workspace rules |
| `mcp-configs/` | Example MCP server configs |
