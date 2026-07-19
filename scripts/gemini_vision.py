"""Direct Gemini vision API — bypasses vision_proxy fallback chain."""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

# Tested working with user's GEMINI_API_KEY (Jul 2026)
DEFAULT_MODEL = "gemini-3.5-flash"
FALLBACK_MODELS = ("gemini-flash-latest", "gemini-3.1-flash-lite", "gemini-2.0-flash-001")

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def _load_api_key() -> str:
    paths = [
        Path(os.environ.get("APPDATA", "")) / "vision-tool" / "config.json",
        Path(__file__).resolve().parents[1] / "vision-for-opencode" / "config.json",
    ]
    for p in paths:
        if p.is_file():
            key = json.loads(p.read_text(encoding="utf-8")).get("GEMINI_API_KEY", "")
            if key:
                return key
    env = os.environ.get("GEMINI_API_KEY", "")
    if env:
        return env
    raise RuntimeError("GEMINI_API_KEY not found. Set in %APPDATA%\\vision-tool\\config.json")


def _image_b64(path: str) -> tuple[str, str]:
    data = Path(path).read_bytes()
    ext = Path(path).suffix.lower()
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(
        ext, "image/png"
    )
    return base64.b64encode(data).decode(), mime


def analyze_image(path: str, prompt: str, model: str | None = None) -> str:
    """Send image + prompt to Gemini. Returns text response."""
    api_key = _load_api_key()
    b64, mime = _image_b64(path)
    models = [model] if model else []
    models.extend(m for m in (DEFAULT_MODEL, *FALLBACK_MODELS) if m not in models)

    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": mime, "data": b64}},
            ]
        }]
    }
    body = json.dumps(payload).encode()

    errors = []
    for m in models:
        url = f"{GEMINI_BASE}/{m}:generateContent?key={api_key}"
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            errors.append(f"{m}: HTTP {e.code}")
        except Exception as e:
            errors.append(f"{m}: {e}")

    raise RuntimeError("All Gemini models failed:\n" + "\n".join(errors))
