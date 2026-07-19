#!/usr/bin/env python3
"""
CDC VIT test browser control — connects via Chrome remote debugging (CDP).

Start Chrome first:
  scripts/start-chrome-debug.ps1
  (or: chrome --remote-debugging-port=9222)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright, Page, Browser
except ImportError:
    print("Install: pip install -r requirements.txt && playwright install chromium", file=sys.stderr)
    sys.exit(1)

CDC_URL_FRAGMENT = "cdc.vit.ac.in/test"
DEFAULT_CDP = "http://127.0.0.1:9222"

_browser: Browser | None = None
_page: Page | None = None
_playwright = None

READ_MCQ_JS = """() => {
  const text = document.body.innerText;
  const qNum = text.match(/Question No : (\\d+)/)?.[1];
  const qText = text.split('Multi Choice Type Question')[1]?.split('Marks')[0]?.trim();
  const options = Array.from(document.querySelectorAll('label'))
    .map(l => l.innerText.trim())
    .filter(t => t !== '');
  return {
    qNum, qText, options,
    section: text.match(/Section \\d+\\/\\d+\\n([^\\(]+)/)?.[1]?.trim()
  };
}"""

CLICK_ANSWER_JS = """(answer) => {
  Array.from(document.querySelectorAll('label'))
    .find(l => l.innerText.trim() === answer)?.click();
  return 'ok';
}"""

CLICK_NEXT_JS = """() => {
  const next = Array.from(document.querySelectorAll('*'))
    .find(el => el.innerText?.trim() === 'Next' && el.children.length === 0);
  (next?.closest('[class*="cursor"]') || next?.parentElement)?.click();
  return 'ok';
}"""

CLICK_PREV_JS = """() => {
  const prev = Array.from(document.querySelectorAll('*'))
    .find(el => el.innerText?.trim() === 'Prev' && el.children.length === 0);
  (prev?.closest('[class*="cursor"]') || prev?.parentElement)?.click();
  return 'ok';
}"""

DISMISS_POPUP_JS = """() => {
  const btn = Array.from(document.querySelectorAll('button, [role="button"]'))
    .find(el => el.innerText?.trim() === 'Okay');
  btn?.click();
  return btn ? 'dismissed' : 'no popup';
}"""

OPEN_LANG_DROPDOWN_JS = """() => {
  Array.from(document.querySelectorAll('span.inner-text'))
    .find(s => /C \\(17\\)|Python/.test(s.innerText))
    ?.parentElement?.click();
  return 'ok';
}"""

SELECT_PYTHON_JS = """() => {
  const item = Array.from(document.querySelectorAll('[role="listitem"], li, div'))
    .find(el => el.innerText?.trim() === 'Python (3.8)');
  item?.click();
  return item ? 'selected' : 'not found';
}"""

GET_LANG_JS = """() => {
  const span = Array.from(document.querySelectorAll('span.inner-text'))
    .find(s => /C \\(17\\)|Python/.test(s.innerText));
  return span?.innerText?.trim() || 'unknown';
}"""

SET_CODE_JS = """(code) => {
  const editor = ace.edit(document.querySelector('.ace_editor'));
  editor.setValue(code, -1);
  editor.session.setMode('ace/mode/python');
  return 'ok';
}"""

AUDIT_SKIPPED_JS = """() => {
  const text = document.body.innerText;
  const m = text.match(/Skipped (\\d+)\\/(\\d+)/);
  return m ? { skipped: parseInt(m[1], 10), total: parseInt(m[2], 10) } : null;
}"""

CLICK_BUTTON_JS = """(label) => {
  const btn = Array.from(document.querySelectorAll('button, [role="button"], *'))
    .find(el => el.innerText?.trim() === label && el.children.length === 0);
  (btn?.closest('[class*="cursor"]') || btn?.parentElement || btn)?.click();
  return btn ? 'clicked' : 'not found';
}"""

GET_BODY_TEXT_JS = "() => document.body.innerText.slice(0, 8000)"


def _require_page() -> Page:
    if _page is None:
        print('Run: .\\scripts\\start-chrome-debug.ps1 then python scripts/cdc_control.py connect', file=sys.stderr)
        sys.exit(1)
    return _page


def connect(cdp_url: str = DEFAULT_CDP) -> None:
    global _browser, _page, _playwright
    _playwright = sync_playwright().start()
    try:
        _browser = _playwright.chromium.connect_over_cdp(cdp_url)
    except Exception as e:
        print(json.dumps({
            "error": "Remote debugging not reachable",
            "cdp": cdp_url,
            "fix": "Run: .\\scripts\\start-chrome-debug.ps1",
            "detail": str(e),
        }))
        sys.exit(1)

    for ctx in _browser.contexts:
        for pg in ctx.pages:
            if CDC_URL_FRAGMENT in pg.url:
                _page = pg
                _page.bring_to_front()
                print(json.dumps({"status": "connected", "url": _page.url, "cdp": cdp_url}))
                return

    if _browser.contexts and _browser.contexts[0].pages:
        _page = _browser.contexts[0].pages[0]
        print(json.dumps({
            "status": "connected",
            "url": _page.url,
            "cdp": cdp_url,
            "warning": f"CDC test tab not found — open {CDC_URL_FRAGMENT}",
        }))
        return

    print(json.dumps({"error": "No tabs open", "fix": "Run start-chrome-debug.ps1 and open your test"}))
    sys.exit(1)


def cmd_read_mcq(_: argparse.Namespace) -> None:
    print(json.dumps(_require_page().evaluate(READ_MCQ_JS), indent=2))


def cmd_answer(args: argparse.Namespace) -> None:
    _require_page().evaluate(CLICK_ANSWER_JS, args.text)
    print(json.dumps({"status": "answered", "text": args.text}))


def cmd_next(_: argparse.Namespace) -> None:
    _require_page().evaluate(CLICK_NEXT_JS)
    print(json.dumps({"status": "next"}))


def cmd_prev(_: argparse.Namespace) -> None:
    _require_page().evaluate(CLICK_PREV_JS)
    print(json.dumps({"status": "prev"}))


def cmd_dismiss_popup(_: argparse.Namespace) -> None:
    print(json.dumps({"status": _require_page().evaluate(DISMISS_POPUP_JS)}))


def cmd_set_language_python(_: argparse.Namespace) -> None:
    page = _require_page()
    page.evaluate(OPEN_LANG_DROPDOWN_JS)
    time.sleep(0.3)
    result = page.evaluate(SELECT_PYTHON_JS)
    time.sleep(0.2)
    print(json.dumps({"status": result, "language": page.evaluate(GET_LANG_JS)}))


def cmd_set_code(args: argparse.Namespace) -> None:
    page = _require_page()
    if args.file:
        code = Path(args.file).read_text(encoding="utf-8")
    elif args.code:
        code = args.code
    else:
        code = sys.stdin.read()
    page.evaluate(SET_CODE_JS, code)
    print(json.dumps({"status": "code set", "chars": len(code)}))


def cmd_compile_run(_: argparse.Namespace) -> None:
    page = _require_page()
    page.evaluate(CLICK_BUTTON_JS, "Compile & Run")
    time.sleep(2)
    text = page.evaluate(GET_BODY_TEXT_JS)
    print(json.dumps({"status": "compile-run clicked", "output_snippet": _snippet(text, ("Compilation", "Sample", "Error"))}))


def cmd_submit_code(_: argparse.Namespace) -> None:
    page = _require_page()
    page.evaluate(CLICK_BUTTON_JS, "Submit Code")
    time.sleep(2)
    text = page.evaluate(GET_BODY_TEXT_JS)
    print(json.dumps({"status": "submit-code clicked", "output_snippet": _snippet(text, ("testcase", "Testcase"))}))


def cmd_audit_skipped(_: argparse.Namespace) -> None:
    result = _require_page().evaluate(AUDIT_SKIPPED_JS)
    print(json.dumps(result or {"skipped": None, "total": None}))


def cmd_snapshot(_: argparse.Namespace) -> None:
    print(_require_page().evaluate(GET_BODY_TEXT_JS))


def cmd_screenshot(args: argparse.Namespace) -> None:
    path = args.output or "screenshots/q.png"
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    _require_page().screenshot(path=path, full_page=True)
    print(json.dumps({"status": "saved", "path": path}))


def cmd_eval(args: argparse.Namespace) -> None:
    result = _require_page().evaluate(args.js)
    print(json.dumps(result, indent=2) if isinstance(result, (dict, list)) else result)


def _snippet(text: str, keys: tuple) -> str:
    for line in text.splitlines():
        if any(k.lower() in line.lower() for k in keys):
            return line.strip()
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(description="CDC browser control via remote debugging")
    parser.add_argument("--cdp", default=DEFAULT_CDP, help="CDP URL (default: http://127.0.0.1:9222)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("connect", help="Connect to Chrome on port 9222").set_defaults(func=lambda a: connect(a.cdp))
    sub.add_parser("read-mcq").set_defaults(func=cmd_read_mcq)
    p = sub.add_parser("answer"); p.add_argument("text"); p.set_defaults(func=cmd_answer)
    sub.add_parser("next").set_defaults(func=cmd_next)
    sub.add_parser("prev").set_defaults(func=cmd_prev)
    sub.add_parser("dismiss-popup").set_defaults(func=cmd_dismiss_popup)
    sub.add_parser("set-language-python").set_defaults(func=cmd_set_language_python)
    p = sub.add_parser("set-code"); p.add_argument("--file"); p.add_argument("--code"); p.set_defaults(func=cmd_set_code)
    sub.add_parser("compile-run").set_defaults(func=cmd_compile_run)
    sub.add_parser("submit-code").set_defaults(func=cmd_submit_code)
    sub.add_parser("audit-skipped").set_defaults(func=cmd_audit_skipped)
    sub.add_parser("snapshot").set_defaults(func=cmd_snapshot)
    p = sub.add_parser("screenshot"); p.add_argument("-o", "--output", default="screenshots/q.png"); p.set_defaults(func=cmd_screenshot)
    p = sub.add_parser("eval"); p.add_argument("js"); p.set_defaults(func=cmd_eval)

    args = parser.parse_args()
    if args.command != "connect":
        connect(args.cdp)
    args.func(args)


if __name__ == "__main__":
    main()
