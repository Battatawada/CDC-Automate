# CDC Practice Mock Automation

This repo automates **TCS NQT practice mocks** on `cdc.vit.ac.in` (not live exams).

When the user asks to run the mock workflow:

1. **Read** `GEMINI.md`, `AGENTS.md`, and `context.md`.
2. **Connect** via CLI: `python scripts/cdc_control.py connect` (see `docs/antigravity.md`).
3. `dismiss-popup` → loop sections with `read-mcq` / `answer` / `next`.
4. **Coding**: `set-language-python` → `set-code` → `compile-run` → `submit-code` → `next`.
5. **Submit Test** when all sections done. **Skipped = 0** per section.

Critical: Python (3.8) only. Do not switch browser tabs.
