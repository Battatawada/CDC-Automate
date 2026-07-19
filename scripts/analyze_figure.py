#!/usr/bin/env python3
"""Figure MCQ pipeline: screenshot -> Gemini vision -> JSON for DeepSeek solver."""

from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VISION_DIR = os.path.join(ROOT, "vision-for-opencode")
sys.path.insert(0, VISION_DIR)

from vision_proxy import analyze  # noqa: E402

DEFAULT_VISION_MODEL = "gemini-2.5-flash"

FIGURE_PROMPT = """Analyze this placement-test MCQ screenshot. Extract ALL visual facts needed to answer.

Include:
- Graphs/charts: axes, labels, values, trends, legend, units
- Dice/patterns/series: exact pattern, orientation, what comes next
- Venn diagrams: counts per region
- Bar/pie charts: heights/slices; note scale (e.g. if 150 sample = 12000 population)
- Cube nets / paper folding: visible faces and fold lines
- OCR: every readable label and number in the image

Question text: {question}

Options:
{options}

Reply with a concise factual description of the figure and relevant numbers only. Do NOT pick A/B/C/D yet."""


def _format_options(options: str) -> str:
    if not options:
        return "(listed in image)"
    if options.strip().startswith("["):
        try:
            return "\n".join(json.loads(options))
        except json.JSONDecodeError:
            pass
    return options


def main() -> None:
    parser = argparse.ArgumentParser(description="Send figure screenshot to Gemini; return analysis for DeepSeek")
    parser.add_argument("screenshot", help="Path to question screenshot (PNG)")
    parser.add_argument("--question", "-q", default="", help="MCQ question text")
    parser.add_argument("--options", "-o", default="", help="Options (newline-separated or JSON array)")
    parser.add_argument("--model", "-m", default=DEFAULT_VISION_MODEL, help="Gemini model (default: gemini-2.5-flash)")
    args = parser.parse_args()

    prompt = FIGURE_PROMPT.format(
        question=args.question or "(see image)",
        options=_format_options(args.options),
    )

    vision_text = analyze(args.screenshot, prompt, args.model)

    out = {
        "solver_model": "opencode/deepseek-v4-flash",
        "vision_model": args.model,
        "screenshot": os.path.abspath(args.screenshot),
        "question": args.question,
        "options": _format_options(args.options),
        "vision_analysis": vision_text,
        "next_step": "DeepSeek: use vision_analysis + question + options to choose exact option label, then answer + next",
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
