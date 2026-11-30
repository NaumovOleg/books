"""Batch text-to-image generation via Recraft's official API.

Docs: https://www.recraft.ai/docs/api-reference/getting-started

The token comes from RECRAFT_API_TOKEN (the name Recraft's docs use). For
compatibility with existing local .env files, RECRAFT_TOKEN and the legacy
``recraft-token`` key are also accepted. Like the Firefly integration, this
module is only ever called by the optional ``kdp.py generate`` command — the
build/validate pipeline itself stays completely offline and deterministic.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from .download import download_image
from .pagefiles import load_pages, select_pages

API_URL = "https://external.api.recraft.ai/v1/images/generations"
DEFAULT_MODEL = "recraftv4_1"
DEFAULT_SIZE = "3:4"
TOKEN_ENV_VARS = ("RECRAFT_API_TOKEN", "RECRAFT_TOKEN", "recraft-token")

# Recraft accepts a fixed set of aspect ratios (see the API appendix). Fixed
# order keeps choose_size() deterministic if two ratios are equally close.
SUPPORTED_RATIOS = (
    "1:1",
    "2:1",
    "1:2",
    "3:2",
    "2:3",
    "4:3",
    "3:4",
    "5:4",
    "4:5",
    "6:10",
    "14:10",
    "10:14",
    "16:9",
    "9:16",
)

_RATIO_RE = re.compile(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")


def require_token() -> str:
    for name in TOKEN_ENV_VARS:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    raise SystemExit(
        "Missing RECRAFT_API_TOKEN. Create a token at "
        "https://www.recraft.ai/app/api/api-keys, copy .env.example to .env, "
        "and fill in RECRAFT_API_TOKEN=your-token."
    )


def resolve_model(explicit: str | None = None) -> str:
    return (explicit or os.environ.get("RECRAFT_MODEL") or DEFAULT_MODEL).strip()


def resolve_style_id(explicit: str | None = None) -> str | None:
    value = (explicit or os.environ.get("RECRAFT_STYLE_ID") or "").strip()
    return value or None


def _ratio_value(label: str) -> float | None:
    match = _RATIO_RE.search(label)
    if not match:
        return None
    width, height = float(match.group(1)), float(match.group(2))
    return width / height if height else None


def choose_size(width_in: float, height_in: float, preferred: str = "") -> str:
    """Pick the Recraft aspect ratio closest to the book's trim size.

    A ``preferred`` hint such as ``"3:4 portrait"`` (book.yaml's
    consistency.aspect_ratio) wins when it parses. Unsupported ratios like
    ``"8.5:11"`` are still understood by their numeric value and rounded to
    the nearest ratio Recraft accepts.
    """
    target = _ratio_value(preferred) if preferred else None
    if target is None:
        target = width_in / height_in
    return min(
        SUPPORTED_RATIOS,
        key=lambda label: abs(target - _ratio_value(label)),
    )


def resolve_size(
    width_in: float = 8.5,
    height_in: float = 11.0,
    preferred: str = "",
    explicit: str | None = None,
) -> str:
    """CLI --size wins, then RECRAFT_IMAGE_SIZE, then the trim-size default."""
    if explicit and explicit.strip():
        return explicit.strip()
    env_size = os.environ.get("RECRAFT_IMAGE_SIZE", "").strip()
    if env_size:
        return env_size
    return choose_size(width_in, height_in, preferred)


def build_payload(
    prompt: str,
    *,
    model: str,
    size: str,
    style_id: str | None = None,
) -> dict:
    payload = {
        "prompt": prompt,
        "model": model,
        "size": size,
        "image_format": "png",
        "response_format": "url",
    }
    if style_id:
        payload["style_id"] = style_id
    return payload


def extract_image_url(response: dict) -> str:
    try:
        return response["data"][0]["url"]
    except (KeyError, IndexError, TypeError):
        raise ValueError(f"No image URL in Recraft response: {response}") from None


def settings_from_config(config) -> dict:
    """Resolve Recraft settings from book.yaml's ``generate:`` section.

    book.yaml is the single source of truth; environment variables remain as
    fallbacks for the individual values left blank there.
    """
    gen = getattr(config, "generate", {}) or {}
    consistency = getattr(config, "consistency", {}) or {}
    return {
        "model": resolve_model(gen.get("model") or None),
        "size": resolve_size(
            getattr(config, "width_in", 8.5),
            getattr(config, "height_in", 11.0),
            consistency.get("aspect_ratio", ""),
            explicit=gen.get("size") or None,
        ),
        "style_id": resolve_style_id(gen.get("style_id") or None),
    }


def auth_headers() -> dict:
    return {
        "Authorization": f"Bearer {require_token()}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def generate_one(
    name: str,
    prompt: str,
    dest_dir: Path,
    *,
    model: str,
    size: str,
    style_id: str | None = None,
    headers: dict | None = None,
    dry_run: bool = False,
) -> Path | None:
    """Generate one image from one prompt; return the saved path or None.

    Shared by the batch ``generate`` command and ``kdp.py regenerate`` so a
    fixed page is produced with exactly the same settings as the original.
    """
    if not prompt or "[SUBJECT" in prompt:
        print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
        return None

    payload = build_payload(prompt, model=model, size=size, style_id=style_id)
    body = json.dumps(payload).encode("utf-8")

    if dry_run:
        print(
            f"{name}: DRY RUN — would POST to {API_URL} "
            f"(model={model}, size={size}, {len(body)} bytes)"
        )
        return None

    dest_dir.mkdir(parents=True, exist_ok=True)
    if headers is None:
        headers = auth_headers()
    req = urllib.request.Request(API_URL, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            response = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"{name}: HTTP {e.code} — {e.read().decode('utf-8', errors='replace')}")
        if e.code == 401:
            print("Token rejected — check RECRAFT_API_TOKEN.")
        return None
    except urllib.error.URLError as e:
        print(f"{name}: network error — {e.reason}")
        return None

    try:
        dest = download_image(extract_image_url(response), dest_dir / f"{name}.png")
    except (ValueError, urllib.error.URLError, OSError) as e:
        print(f"{name}: download failed — {e}")
        return None

    print(f"{name}: saved -> {dest}")
    return dest


def generate_book(
    book_dir: Path,
    *,
    delay: float = 2.0,
    start: int = 1,
    limit: int | None = None,
    include_cover: bool = True,
    dry_run: bool = False,
    model: str | None = None,
    size: str | None = None,
    style_id: str | None = None,
    width_in: float = 8.5,
    height_in: float = 11.0,
    aspect_ratio_hint: str = "",
) -> int:
    """POST one Recraft request per prompt file and save results in input/.

    Returns the number of images generated and downloaded.
    """
    resolved_model = resolve_model(model)
    resolved_size = resolve_size(
        width_in, height_in, aspect_ratio_hint, explicit=size
    )
    resolved_style_id = resolve_style_id(style_id)

    pages = select_pages(load_pages(book_dir, include_cover), start, limit)
    input_dir = book_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    headers = None if dry_run else auth_headers()

    done = 0
    for name, prompt in pages:
        dest = generate_one(
            name,
            prompt,
            input_dir,
            model=resolved_model,
            size=resolved_size,
            style_id=resolved_style_id,
            headers=headers,
            dry_run=dry_run,
        )
        if dest is not None:
            done += 1
            time.sleep(delay)

    return done
