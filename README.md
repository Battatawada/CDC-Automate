# CDC Automate

AI-agent workflow for completing **VIT CDC placement practice mocks** on [cdc.vit.ac.in/test](https://cdc.vit.ac.in/test).

The agent **reads, reasons, and acts** in the browser itself. No external solver scripts, no headless automation loops — open the test, ask your AI to complete it, and it works through every section.

**Repo:** [github.com/Battatawada/CDC-Automate](https://github.com/Battatawada/CDC-Automate)

---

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

---

## Full setup (step by step)

### 1. Prerequisites

- Windows 10/11 + Google Chrome
- [Cursor](https://cursor.com) (recommended IDE)
- VIT CDC account at [cdc.vit.ac.in](https://cdc.vit.ac.in)
- Git

### 2. Clone and open

```powershell
git clone https://github.com/Battatawada/CDC-Automate.git
cd CDC-Automate
```

Open the folder in Cursor: **File → Open Folder**.

### 3. Browser MCP (automatic in Cursor)

Cursor includes **cursor-ide-browser** — no extra MCP config needed. The project rule at `.cursor/rules/cdc-vit-test.mdc` loads automatically.

### 4. Open your practice test

1. Log in at [cdc.vit.ac.in](https://cdc.vit.ac.in) in Chrome (not incognito).
2. Start a practice mock — URL: `https://cdc.vit.ac.in/test?id=...`
3. Keep that tab open. **Do not switch tabs** during the test.

### 5. Run the agent

In Cursor chat:

```
Complete this CDC practice test. Read AGENTS.md and context.md first.
```

The agent will dismiss the proctoring popup, solve all MCQs, write Python for coding, and submit when done.

### 6. Verify

- **Skipped = 0** on every section before moving on
- Coding: language must be **Python (3.8)**, all test cases pass
- **Submit Test** only when sections 1–5 are complete

> **Detailed guide:** [docs/setup.md](docs/setup.md) — CLI fallback, Gemini vision, OpenCode, Antigravity, troubleshooting.

---

## Project structure

```
CDC-Automate/
├── README.md              # This file
├── AGENTS.md              # Agent instructions (start here)
├── context.md             # UI layout, CDP snippets, coding templates
├── docs/
│   ├── setup.md           # Full setup guide
│   └── ide-setup.md       # Per-IDE browser methods
├── .cursor/rules/         # Cursor rule → points to AGENTS.md
├── scripts/               # Optional helpers (fallback only)
│   ├── cdc_control.py     # CDP browser control via Playwright
│   ├── gemini_vision.py    # Direct Gemini API for figures
│   ├── analyze_figure.py  # Figure MCQ → JSON for agent
│   └── start-chrome-debug.ps1
└── vision-for-opencode/   # Optional vision MCP server
```

---

## AI-first vs scripts

| Approach | Role |
|----------|------|
| **AI agent (primary)** | Reads questions via browser, reasons, clicks answers, writes code |
| **Scripts (fallback)** | `cdc_control.py` for IDEs without browser MCP, or debugging |

The agent should **not** delegate solving to external API loops. It uses its own intelligence for every question.

---

## Critical rules

1. **Python (3.8) only** for coding — default is C; wrong language = `Compilation failed`
2. Use `print(value, end='')` — trailing newlines fail hidden tests
3. **Do not switch browser tabs** during proctored tests
4. **Skipped = 0** per section before moving on
5. **Submit Test** only when all sections are complete

---

## Optional setups

| Setup | When | Guide |
|-------|------|-------|
| CLI fallback | IDE has no browser MCP | [docs/setup.md § CLI](docs/setup.md#optional--cli-fallback-setup) |
| Gemini vision | Complex figure MCQs | [docs/setup.md § Gemini](docs/setup.md#optional--gemini-vision-for-figure-mcqs) |
| OpenCode Zen | Using OpenCode CLI | [docs/opencode.md](docs/opencode.md) |
| Antigravity | Using Antigravity IDE | [docs/antigravity.md](docs/antigravity.md) |

Quick CLI fallback:

```powershell
pip install -r requirements.txt
playwright install chromium
.\scripts\start-chrome-debug.ps1
python scripts/cdc_control.py connect
```

---

## License

For authorized VIT CDC practice-mock use only.
