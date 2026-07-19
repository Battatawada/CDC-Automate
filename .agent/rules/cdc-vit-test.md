# CDC VIT Test Automation

**Shared rules live in `AGENTS.md`** — read that file first.

When the user asks to complete/solve a test, or a browser tab is on `cdc.vit.ac.in/test`:

1. **Read** `AGENTS.md` and `context.md`.
2. **Browser control:** Use built-in browser tools or `cursor-ide-browser` MCP. Solve all questions with your own reasoning — scripts are fallback only.
3. Dismiss proctoring **Okay** popup → work through all sections.
4. **MCQ**: read question → solve → click exact label → **Next**. Zero skipped.
5. **Coding (section 5)**: **Python (3.8)** only, `print(x, end='')`, **Compile & Run** → **Submit Code** (all pass) → **Next**.
6. **Submit Test** only when every section is complete.

Critical: Python in C compiler = `Compilation failed`. Verify dropdown says `Python (3.8)`.
