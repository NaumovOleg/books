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

from .download import download_image, force_monochrome
from .pagefiles import load_pages, select_pages

API_URL = "https://external.api.recraft.ai/v1/images/generations"
UPSCALE_URL = "https://external.api.recraft.ai/v1/images/crispUpscale"
# Cheap 1K generation + Recraft's crisp upscale is the default combo: 1K is
# $0.035/image and crisp upscale is $0.004/image, together ~$0.039/image.
# That beats the 2K Pro model ($0.21/image) for bold line art: a 896x1216 page
# comes back from crispUpscale at 3018x4096 (~377 DPI on the printable area).
# Model/size/style/upscale are configured in .env, not in book.yaml.
DEFAULT_MODEL = "recraftv4_1"
DEFAULT_SIZE = "3:4"
DEFAULT_UPSCALE = "crisp"
SUPPORTED_UPSCALE = {"crisp", "none"}
TOKEN_ENV_VARS = ("RECRAFT_API_TOKEN", "RECRAFT_TOKEN", "recraft-token")

# Appended to prompts at generation time to prevent solid black filled areas.
# Line art must be colorable: only outlines/details in black, interiors white.
NO_SOLID_FILLS_INSTRUCTION = (
    "\n\nCRITICAL: pure black-and-white line art ONLY. "
    "Black is for thin outlines and fine details ONLY — NEVER fill large areas, "
    "shapes, or backgrounds solid black. All interiors and backgrounds stay "
    "pure white so a child can color them in. No solid black fills, no silhouettes, "
    "no heavy black patches."
)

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


def resolve_upscale(explicit: str | None = None) -> str:
    """``crisp`` (cheap API upscale, default) or ``none`` (raw generator output)."""
    value = (
        explicit
        or os.environ.get("RECRAFT_UPSCALE")
        or DEFAULT_UPSCALE
    ).strip().lower()
    if value not in SUPPORTED_UPSCALE:
        raise SystemExit(
            f"Unsupported RECRAFT_UPSCALE '{value}'. "
            f"Supported: {', '.join(sorted(SUPPORTED_UPSCALE))}"
        )
    return value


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


def extract_upscale_url(response: dict) -> str:
    try:
        return response["image"]["url"]
    except (KeyError, TypeError):
        raise ValueError(f"No upscaled image URL in Recraft response: {response}") from None


def upscale_image_url(
    name: str, image_url: str, headers: dict, *, timeout: int = 120
) -> tuple[str, bool]:
    """Run Recraft's cheap crisp upscale on a generated image URL.

    Returns ``(url, did_upscale)``. On an API/network error the original URL
    is returned so generation still produces a page, with a printed warning.
    """
    body = json.dumps({"image_url": image_url, "image_format": "png"}).encode("utf-8")
    req = urllib.request.Request(
        UPSCALE_URL, data=body, headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            response = json.loads(resp.read())
        return extract_upscale_url(response), True
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        print(f"{name}: crisp upscale HTTP {e.code} — {detail}; keeping original")
    except urllib.error.URLError as e:
        print(f"{name}: crisp upscale network error — {e.reason}; keeping original")
    except (ValueError, json.JSONDecodeError) as e:
        print(f"{name}: crisp upscale response error — {e}; keeping original")
    return image_url, False


def settings_from_config(config) -> dict:
    """Resolve Recraft quality settings from .env (model/size/style/upscale).

    book.yaml only selects the provider (``generate.provider``) and supplies
    the trim-size/aspect-ratio hint used when ``RECRAFT_IMAGE_SIZE`` is blank.
    Keeping the model in .env makes it cheap to switch between the 1K+crisp
    combo and the expensive Pro model without editing each book's config.
    """
    consistency = getattr(config, "consistency", {}) or {}
    return {
        "model": resolve_model(),
        "size": resolve_size(
            getattr(config, "width_in", 8.5),
            getattr(config, "height_in", 11.0),
            consistency.get("aspect_ratio", ""),
        ),
        "style_id": resolve_style_id(),
        "upscale": resolve_upscale(),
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
    upscale: str | None = None,
    headers: dict | None = None,
    dry_run: bool = False,
    monochrome: bool = False,
    monochrome_threshold: int = 170,
    no_solid_fills: bool = True,
) -> Path | None:
    """Generate one image from one prompt; return the saved path or None.

    Shared by the batch ``generate`` command and ``kdp.py regenerate`` so a
    fixed page is produced with exactly the same settings as the original.
    """
    if not prompt or "[SUBJECT" in prompt:
        print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
        return None

    # Append no-solid-fills instruction to keep line art colorable.
    if no_solid_fills and name not in ("cover", "cover_back"):
        prompt = prompt + NO_SOLID_FILLS_INSTRUCTION

    resolved_upscale = resolve_upscale(upscale)
    payload = build_payload(prompt, model=model, size=size, style_id=style_id)
    body = json.dumps(payload).encode("utf-8")

    if dry_run:
        print(
            f"{name}: DRY RUN — would POST to {API_URL} "
            f"(model={model}, size={size}, upscale={resolved_upscale}, {len(body)} bytes)"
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

    image_url = extract_image_url(response)
    did_upscale = False
    if resolved_upscale == "crisp":
        image_url, did_upscale = upscale_image_url(name, image_url, headers)

    try:
        dest = download_image(image_url, dest_dir / f"{name}.png")
    except (ValueError, urllib.error.URLError, OSError) as e:
        print(f"{name}: download failed — {e}")
        return None

    if monochrome and name not in ("cover", "cover_back"):
        dest = force_monochrome(dest, threshold=monochrome_threshold)

    suffix = " (crisp-upscaled)" if did_upscale else ""
    print(f"{name}: saved -> {dest}{suffix}")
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
    upscale: str | None = None,
    width_in: float = 8.5,
    height_in: float = 11.0,
    aspect_ratio_hint: str = "",
    monochrome: bool = False,
    monochrome_threshold: int = 170,
    no_solid_fills: bool = True,
    skip_existing: bool = True,
) -> int:
    """POST one Recraft request per prompt file and save results in input/.

    Returns the number of images generated and downloaded.
    """
    resolved_model = resolve_model(model)
    resolved_size = resolve_size(
        width_in, height_in, aspect_ratio_hint, explicit=size
    )
    resolved_style_id = resolve_style_id(style_id)
    resolved_upscale = resolve_upscale(upscale)

    pages = select_pages(load_pages(book_dir, include_cover), start, limit)
    input_dir = book_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    headers = None if dry_run else auth_headers()

    done = 0
    for name, prompt in pages:
        # Skip if already exists in input/
        if skip_existing and any(input_dir.glob(f"{name}.*")):
            print(f"{name}: skipped (already exists in input/)")
            continue
        dest = generate_one(
            name,
            prompt,
            input_dir,
            model=resolved_model,
            size=resolved_size,
            style_id=resolved_style_id,
            upscale=resolved_upscale,
            headers=headers,
            dry_run=dry_run,
            monochrome=monochrome,
            monochrome_threshold=monochrome_threshold,
            no_solid_fills=no_solid_fills,
        )
        if dest is not None:
            done += 1
            time.sleep(delay)

    return done
