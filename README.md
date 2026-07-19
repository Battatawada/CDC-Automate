# CDC Automate

AI-agent workflow for completing **VIT CDC placement practice mocks** on [cdc.vit.ac.in/test](https://cdc.vit.ac.in/test).

The agent **reads, reasons, and acts** in the browser itself. No external solver scripts, no headless automation loops — just open the test, ask your AI to complete it, and it works through every section.

## How it works

```
You open the test in Chrome
        ↓
AI agent reads AGENTS.md + context.md
        ↓
Browser MCP: read question → solve → click answer → Next
        ↓
Repeat until all 5 sections done → Submit Test
```

| Section | What the AI does |
|---------|------------------|
| 1–4 (MCQ) | Extract question/options, reason, click exact option label, Next |
| Visual MCQs | Screenshot → vision analysis → answer |
| 5 (Coding) | Write Python (3.8), Compile & Run, Submit Code, Next |

**Zero skipped questions.** Coding must pass all test cases before moving on.

## Quick start (Cursor)

1. **Clone and open in Cursor**

   ```powershell
   git clone https://github.com/Battatawada/CDC-Automate.git
   cd CDC-Automate
   ```

2. **Open the test** — log in at [cdc.vit.ac.in](https://cdc.vit.ac.in) and start a practice mock (`/test?id=...`).

3. **Ask the agent** — in Cursor chat:

   > Complete this CDC practice test. Read AGENTS.md first.

   The built-in **cursor-ide-browser** MCP handles all page interaction. The agent uses its own model to solve MCQs and write code.

4. **Done** — agent dismisses the proctoring popup, works through sections 1–5, and clicks Submit Test when finished.

No CLI scripts required for the primary workflow.

## Project structure

```
CDC-Automate/
├── AGENTS.md              # Agent instructions (start here)
├── context.md             # UI layout, CDP snippets, coding templates
├── .cursor/rules/         # Cursor rule → points to AGENTS.md
├── scripts/               # Optional CLI helpers (fallback only)
│   ├── cdc_control.py     # CDP browser control via Playwright
│   ├── analyze_figure.py  # Gemini vision for figure MCQs
│   └── start-chrome-debug.ps1
├── docs/                  # IDE-specific setup guides
└── vision-for-opencode/   # Optional vision MCP server
```

## AI-first vs scripts

| Approach | Role |
|----------|------|
| **AI agent (primary)** | Reads questions via browser, reasons, clicks answers, writes code |
| **Scripts (fallback)** | `cdc_control.py` for IDEs without browser MCP, or debugging |

The agent should **not** delegate solving to external APIs or script loops. It uses its own intelligence for every question.

## Critical rules

1. **Python (3.8) only** for coding — default is C; wrong language = `Compilation failed`
2. Use `print(value, end='')` — trailing newlines fail hidden tests
3. **Do not switch browser tabs** during proctored tests
4. **Skipped = 0** per section before moving on
5. **Submit Test** only when all sections are complete

## Optional: CLI fallback

For IDEs without browser MCP (OpenCode, Antigravity, etc.):

```powershell
pip install -r requirements.txt
playwright install chromium
.\scripts\start-chrome-debug.ps1
python scripts/cdc_control.py connect
```

See [docs/ide-setup.md](docs/ide-setup.md) for other IDEs.

## Optional: OpenCode Zen

`opencode.json` is included for [OpenCode](https://opencode.ai) users. See [docs/opencode.md](docs/opencode.md).

## Optional: Vision for figure questions

For image-based MCQs when not using the agent's built-in vision:

```powershell
pip install -r vision-for-opencode/requirements.txt
copy vision-for-opencode\config.json.example vision-for-opencode\config.json
# Add your GEMINI_API_KEY to config.json
```

## License

For authorized VIT CDC practice-mock use only.
