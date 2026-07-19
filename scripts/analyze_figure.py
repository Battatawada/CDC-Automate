#!/usr/bin/env python3
"""Figure MCQ: screenshot -> Gemini vision -> JSON for DeepSeek."""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_vision import DEFAULT_MODEL, analyze_image  # noqa: E402

FIGURE_PROMPT = """Analyze this placement-test MCQ screenshot. Extract ALL visual facts needed to answer.

Include:
- Graphs/charts: axes, labels, values, trends, legend, units, exact bar heights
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
    parser = argparse.ArgumentParser(description="Gemini vision for figure MCQs")
    parser.add_argument("screenshot", help="PNG screenshot path")
    parser.add_argument("--question", "-q", default="")
    parser.add_argument("--options", "-o", default="")
    parser.add_argument(
        "--model", "-m", default=DEFAULT_MODEL,
        help=f"Gemini model (default: {DEFAULT_MODEL})",
    )
    args = parser.parse_args()

    prompt = FIGURE_PROMPT.format(
        question=args.question or "(see image)",
        options=_format_options(args.options),
    )

    vision_text = analyze_image(args.screenshot, prompt, args.model)

    print(json.dumps({
        "solver_model": "opencode/deepseek-v4-flash-free",
        "vision_model": args.model or DEFAULT_MODEL,
        "screenshot": os.path.abspath(args.screenshot),
        "question": args.question,
        "options": _format_options(args.options),
        "vision_analysis": vision_text,
        "next_step": "DeepSeek: use vision_analysis + options, pick exact label, then answer and next",
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
