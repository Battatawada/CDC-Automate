# CDC VIT Practice Mock — OpenCode Zen (Hybrid MCP)

**You are the solver.** Use MCP tools directly. **Do NOT run `cdc_control.py`, `analyze_figure.py`, or `vision_proxy.py`.**

Portal: `cdc.vit.ac.in/test` · Model: `opencode/deepseek-v4-flash-free` (DeepSeek reasons everything)

---

## Session order (STRICT — follow this sequence)

```
1. TEXT MCQs first     → playwright + DeepSeek only (skip visuals)
2. CODING second       → playwright + Python 3.8, all testcases must pass
3. VISUAL MCQs last    → playwright screenshot + vision-tool Gemini
4. Submit Test         → only when Skipped = 0 in every section
```

**Never use scripts from `scripts/` for browser or vision.** MCP tools only.

---

## Phase 1 — Text MCQs (playwright + DeepSeek)

**Goal:** Clear all text-only questions in sections 1–4 before coding or vision.

1. **playwright:** navigate to test → dismiss proctoring **Okay** popup
2. For each question (sections 1–4):
   - **playwright** `browser_snapshot` → read question + options
   - **If text-only** (no graph/chart/figure/dice/pattern/image): **solve yourself (DeepSeek)** → click exact option label → **Next**
   - **If visual** (graph, chart, figure, dice, pattern, venn, bar, pie, cube, image, `shown below`, or empty text with image): click **Skip** or **Next** without answering — **do NOT call vision-tool yet**
3. Use the left question grid to move through all questions in the section
4. Repeat for sections 1→4 (switch via header dropdown)
5. Text questions in a section should be answered; visual ones stay **Skipped** until Phase 3

**chrome-devtools** is optional fallback if playwright can't see the logged-in tab (after `start-chrome-debug.ps1`). Prefer **playwright** for speed.

---

## Phase 2 — Coding (section 5)

**Goal:** All hidden testcases pass before moving on.

1. Switch to **Section 5** via header dropdown
2. **playwright** `browser_evaluate` — language dropdown → **Python (3.8)** (never leave C selected)
3. **playwright** `browser_evaluate` — Ace `setValue` with your Python (`print(x, end='')`)
4. Click **Compile & Run** → wait until all sample cases pass
5. Click **Submit Code** → repeat until **6/6 Testcases Passed** (or all pass)
6. Click **Next** when coding is done

See `context.md` for Ace editor JS snippets and Python templates.

---

## Phase 3 — Visual MCQs (playwright + Gemini — LAST)

**Goal:** Answer every skipped figure question. Run this phase **only after** Phase 1 text and Phase 2 coding are complete.

### Vision models (vision-tool MCP only)

| Model | When |
|-------|------|
| **`gemini-3.5-flash`** | **Default** — use for every figure |
| `gemini-3.1-flash-lite` | If rate-limited — cheapest, lowest token use |
| `gemini-flash-latest` | Fallback if 3.5 fails |

**Never use:** `vision_proxy.py`, `analyze_figure.py`, or shell scripts for vision.

### Per skipped visual question

1. **playwright:** navigate to question via left grid (red / Skipped)
2. **playwright:** `browser_take_screenshot` → save `screenshots/q{N}.png`
3. **vision-tool:** `analyze_image(path="screenshots/q{N}.png", prompt="Extract all labels, values, chart data, dice faces, pattern details needed to answer the MCQ...", model="gemini-3.5-flash")`
4. **You (DeepSeek):** read Gemini output → pick exact option label
5. **playwright:** click label → confirm question shows Answered
6. Repeat for every skipped visual across sections 1–4

---

## Phase 4 — Submit

- Audit each section: **Skipped = 0** in left sidebar
- Click **Submit Test** only when all sections complete

---

## MCP setup

| MCP | Use |
|-----|-----|
| **playwright** | **Primary** — navigate, snapshot, click, screenshot, evaluate |
| **chrome-devtools** | Logged-in Chrome on port 9222 (optional; run `start-chrome-debug.ps1` first) |
| **vision-tool** | **Phase 3 only** — `analyze_image` with working Gemini models |

Verify: `/mcp` → `playwright` + `chrome-devtools` + `vision-tool` connected.

---

## Critical rules

1. **Order:** text → coding → visuals — do not call Gemini during Phase 1
2. **YOU solve** — DeepSeek picks every answer; Gemini only describes images in Phase 3
3. **MCP only** — no `python scripts/cdc_control.py` or `analyze_figure.py`
4. **playwright first** for all browser actions
5. **Skipped = 0** before Submit Test
6. **Python (3.8)** only for coding; `print(x, end='')` for output
7. Do not switch tabs during proctored mocks

---

## CLI fallback (emergency only)

If MCP fails completely:

```powershell
.\scripts\start-chrome-debug.ps1
python scripts/cdc_control.py connect
```

---

## References

- `context.md` — CDP JS for `browser_evaluate` (Ace editor, MCQ read)
- `docs/opencode.md` — OpenCode Zen setup
