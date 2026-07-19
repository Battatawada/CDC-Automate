# CDC VIT Placement Test — Agent Context

Use this when automating **TCS NQT / company practice tests** on `https://cdc.vit.ac.in/test?id=...`.
UI is the same across tests; only questions change.

> **Cross-IDE entry point:** Read `AGENTS.md` first. This file is the shared knowledge base for any AI IDE (Cursor, Antigravity, Claude Code, Windsurf, etc.).

## Goal

Complete every section, every question. **Zero skipped.** For coding: **Python only**, all test cases pass before submit.

---

## Browser control adapters

Pick **one** method based on what your IDE supports. All methods use the same CDP snippets below.

| IDE / tool | Method | How to connect |
|------------|--------|----------------|
| **Cursor** | `cursor-ide-browser` MCP | `browser_tabs` → find `cdc.vit.ac.in/test` → `browser_lock` |
| **Any IDE with Playwright MCP** | Playwright MCP | `browser_navigate` / snapshot on test URL; use `browser_evaluate` for JS snippets |
| **Antigravity** | Chrome integration or CLI | Built-in browser tools, or `python scripts/cdc_control.py` |
| **Any IDE with shell** | CLI (recommended fallback) | `python scripts/cdc_control.py connect` — see `docs/ide-setup.md` |
| **Custom MCP** | Raw CDP | Paste snippets into `Runtime.evaluate` |

### Cursor workflow

1. `browser_tabs` list → find tab with `cdc.vit.ac.in/test`
2. `browser_lock` on that tab
3. Dismiss `Okay` on proctoring popup if shown (tab-switch warning)
4. `browser_unlock` when done

### CLI workflow (universal)

```bash
pip install -r requirements.txt && playwright install chromium
# Chrome must be running with: --remote-debugging-port=9222
python scripts/cdc_control.py connect
python scripts/cdc_control.py dismiss-popup
python scripts/cdc_control.py read-mcq
python scripts/cdc_control.py answer "Exact option text"
python scripts/cdc_control.py next
```

### Playwright MCP workflow

Map Cursor MCP calls to Playwright MCP equivalents:

| Action | Cursor MCP | Playwright MCP |
|--------|------------|----------------|
| Read page | `browser_cdp` → `Runtime.evaluate` | `browser_evaluate` with JS snippet |
| Click | `browser_click` | `browser_click` on ref from snapshot |
| Screenshot | `browser_take_screenshot` | `browser_take_screenshot` |
| Type in editor | `browser_evaluate` (Ace `setValue`) | `browser_evaluate` (Ace `setValue`) |

**Do not switch tabs** — proctored tests track tab switches. Reuse the user's logged-in session.

---

## Platform layout

| Area | Content |
|------|---------|
| Header | Section dropdown, timer, **Submit Test** |
| Left | Question grid (1–N), status: Answered / Skipped / Not Viewed |
| Center | Question text (MCQ) or problem statement (coding) |
| Right | Options (labels) or Ace code editor |

### Sections (typical TCS NQT Practice Test)

| # | Name | ~Questions |
|---|------|------------|
| 1 | Numerical Ability | 20 |
| 2 | Verbal Ability | 25 |
| 3 | Reasoning Ability | 20 |
| 4 | Advanced Aptitude | 15 |
| 5 | Advance Coding Ability | 3 |

Switch section via header dropdown (`Section X/5 | ...`).

---

## CDP helpers (paste into `browser_cdp` → `Runtime.evaluate`)

### Read current MCQ

```js
(() => {
  const text = document.body.innerText;
  const qNum = text.match(/Question No : (\d+)/)?.[1];
  const qText = text.split('Multi Choice Type Question')[1]?.split('Marks')[0]?.trim();
  const options = Array.from(document.querySelectorAll('label'))
    .map(l => l.innerText.trim())
    .filter(t => t && !/^\d+$/.test(t));
  return { qNum, qText, options, section: text.match(/Section \d+\/\d+\n([^\(]+)/)?.[1]?.trim() };
})()
```

### Select answer + Next

```js
((answer) => {
  Array.from(document.querySelectorAll('label'))
    .find(l => l.innerText.trim() === answer)?.click();
  const next = Array.from(document.querySelectorAll('*'))
    .find(el => el.innerText?.trim() === 'Next' && el.children.length === 0);
  (next?.closest('[class*="cursor"]') || next?.parentElement)?.click();
  return 'ok';
})('EXACT_OPTION_TEXT')
```

### Prev

```js
(() => {
  const prev = Array.from(document.querySelectorAll('*'))
    .find(el => el.innerText?.trim() === 'Prev' && el.children.length === 0);
  (prev?.closest('[class*="cursor"]') || prev?.parentElement)?.click();
})()
```

### Jump to question number

Click `menuitemradio` in left grid or question number button in sidebar.

### Audit skipped

Check left sidebar: `Skipped X/Y` must be **0/Y** before finishing a section. If skipped > 0, open red/unanswered numbers and answer them.

---

## MCQ sections (1–4)

1. Extract question + options via CDP
2. Solve (math / verbal / reasoning)
3. Click **exact** label text (case-sensitive)
4. Click **Next** (not Submit Test)
5. Visual questions (graphs, dice, paper-fold, pattern series): use **figure pipeline** below

### Figure pipeline (OpenCode Zen + Gemini)

**`opencode/deepseek-v4-flash`** (Zen) orchestrates via CLI. **Gemini 2.5 Flash** (local) describes images only.

```
opencode run --auto  →  cdc_control.py screenshot  →  analyze_figure.py  →  DeepSeek answers  →  answer → next
```

```bash
python scripts/cdc_control.py screenshot -o screenshots/q12.png
python scripts/analyze_figure.py screenshots/q12.png \
  -q "What comes next in the series?" \
  -o '["Option A text","Option B text","Option C text","Option D text"]'
```

Gemini returns JSON with `vision_analysis`. DeepSeek uses that + options to pick the **exact label text**.

**MCP alternative:** `analyze_image(path="screenshots/q12.png", prompt="...figure prompt from above...")` via vision-tool.

**When to trigger:** graph, chart, figure, diagram, dice, pattern, venn, bar, pie, cube, net, fold, series, image, `shown below`, `given below`, or empty `qText` with image on page.

### Common pitfalls

- **Data sufficiency**: read which statements are needed
- **Venn / bar charts**: screenshot required; scale sample → population with `(count/150)*12000` when stated
- **Cube nets / paper folding**: screenshot required
- **Grammar**: pick formal / corrected sentence without redundancy

---

## Coding section (5) — CRITICAL

### Language

**Always set Python (3.8)** before writing code.

C dropdown shows `C (17)` by default. Python code in C compiler → `Compilation failed`.

```js
// Open language dropdown
(() => {
  Array.from(document.querySelectorAll('span.inner-text'))
    .find(s => /C \(17\)|Python/.test(s.innerText))
    ?.parentElement?.click();
})()

// Select Python — click listitem "Python (3.8)"
```

Verify dropdown shows `Python (3.8)` before proceeding.

### Set code (Ace editor)

```js
(() => {
  const code = `YOUR_PYTHON_HERE`;
  const editor = ace.edit(document.querySelector('.ace_editor'));
  editor.setValue(code, -1);
  editor.session.setMode('ace/mode/python');
  return 'ok';
})()
```

### Output format

Use `print(value, end='')` — extra newlines/spaces fail hidden tests.

### Submit flow (mandatory)

1. **Compile & Run** → wait for `Compilation successful`
2. Confirm sample pass: `X/X Sample testcase passed`
3. **Submit Code** → confirm `6/6 Testcases Passed` (or full count shown)
4. Only then **Next** / next question

Never submit code while language is still C.

### Known problem patterns

| Pattern | Approach |
|---------|----------|
| Count elements > all prior | `count=1`, track `max_val`, increment when `arr[i] > max_val` |
| Car rental R1/N/R2/X minutes | `hr = (X + 59) // 60` (ceiling hours). If `hr > N`: `N*R1 + (hr-N)*R2`, else `N*R1` |
| `*` vs `#` string | `print(s.count('*') - s.count('#'), end='')` |

### Python templates

**Greater than all prior:**
```python
n = int(input())
arr = list(map(int, input().split()))
count = 1
max_val = arr[0]
for i in range(1, n):
    if arr[i] > max_val:
        count += 1
        max_val = arr[i]
print(count, end='')
```

**Car rental:**
```python
R1 = int(input())
N = int(input())
R2 = int(input())
X = int(input())
hr = (X + 59) // 60
if hr > N:
    cost = N * R1 + (hr - N) * R2
else:
    cost = N * R1
print(cost, end='')
```

**Star/hash diff:**
```python
s = input().strip()
print(s.count('*') - s.count('#'), end='')
```

---

## Buttons reference

| Button | Action |
|--------|--------|
| Next | Save answer, go to next question |
| Prev | Previous question |
| Clear | Clear selected option / editor |
| Compile & Run | Run samples (coding) |
| Submit Code | Final submit coding answer |
| Submit Test | End entire test — only when ALL sections done |

---

## New test checklist

- [ ] Lock browser on `cdc.vit.ac.in/test` tab
- [ ] Dismiss proctoring popup if any
- [ ] For each section 1→5: answer all, **Skipped = 0**
- [ ] Coding: Python → compile → all pass → submit code
- [ ] Submit Test only after section 5 coding complete
- [ ] Unlock browser

---

## Local verify (optional)

Run Python logic locally before submit when unsure:

```bash
python -c "..." 
```

---

## Student context (this workspace)

- Portal: `cdc.vit.ac.in`
- Roll: `23BCY10126`
- Tests: TCS_NQT_D Practice Test_1 … _10, Updated Mock Tests
- email: pracheer2023@gmail.com
- password: JonMon8888
