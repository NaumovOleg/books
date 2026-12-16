"""Batch text-to-image generation via Recraft's official API.

Docs: https://www.recraft.ai/docs/api-reference/getting-started

The token comes from RECRAFT_API_TOKEN (the name Recraft's docs use). For
compatibility with existing local .env files, RECRAFT_TOKEN and the legacy
``recraft-token`` key are also accepted. This module is only ever called by the
optional ``kdp.py generate`` command — the build/validate pipeline itself stays
completely offline and deterministic.
"""
from __future__ import annotations

import json
import mimetypes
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
STYLE_URL = "https://external.api.recraft.ai/v1/styles"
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


def is_quiet() -> bool:
    """When ``QUIET=true`` in the environment (or .env), generation requests
    are not sent to Recraft — they are serialized to
    ``<book_dir>/request.json`` instead. Useful for offline debugging."""
    return os.environ.get("QUIET", "").strip().lower() in {"1", "true", "yes", "on"}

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
    """Resolve the Recraft aspect ratio for generation.

    Priority:
      1. CLI ``--size`` (``explicit``)
      2. ``book.yaml`` → ``trim_size`` (width_in / height_in) — mapped to the
         nearest ratio Recraft accepts (``SUPPORTED_RATIOS`` is the mapper)
      3. ``book.yaml`` → ``consistency.aspect_ratio`` hint (``preferred``)
      4. ``RECRAFT_IMAGE_SIZE`` env var
      5. Trim-size default
    """
    if explicit and explicit.strip():
        return explicit.strip()

    # book.yaml trim_size has priority over the aspect_ratio hint.
    target = width_in / height_in if height_in else None
    if target is not None:
        return choose_size(width_in, height_in, "")

    # Fall back to consistency.aspect_ratio if trim_size is unavailable.
    if preferred and preferred.strip():
        return choose_size(width_in, height_in, preferred)

    env_size = os.environ.get("RECRAFT_IMAGE_SIZE", "").strip()
    if env_size:
        return env_size

    return choose_size(width_in, height_in, "")


def build_payload(
    prompt: str,
    *,
    model: str,
    size: str,
    style_id: str | None = None,
    style_reference_paths: list[Path] | None = None,
    style_match: str | None = None,
) -> tuple[bytes, str]:
    """Build the Recraft generate request body.

    Returns ``(body_bytes, content_type)``. When style reference files are
    given the body is ``multipart/form-data`` with the files as the
    ``style_references`` parts. Otherwise it is plain JSON (optionally with
    ``style_id`` if a saved style is being reused).
    """
    fields = {
        "prompt": prompt,
        "model": model,
        "size": size,
        "image_format": "png",
        "response_format": "url",
    }
    # style_id and style references are mutually exclusive — Recraft rejects
    # requests with both. A saved style_id wins; fall back to uploading
    # reference files directly when no saved style exists.
    if style_id:
        fields["style_id"] = style_id
        return json.dumps(fields).encode("utf-8"), "application/json"
    if style_reference_paths:
        if style_match:
            fields["style_match"] = style_match
        return _build_multipart(fields, style_reference_paths)
    return json.dumps(fields).encode("utf-8"), "application/json"


def _build_multipart(
    fields: dict[str, str], ref_paths: list[Path]
) -> tuple[bytes, str]:
    """Build a ``multipart/form-data`` body with ``style_references`` as file
    parts plus every other field as a text part."""
    boundary = "----RecraftKDPBoundary"
    parts: list[bytes] = []
    for key, value in fields.items():
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{key}"\r\n'
            "\r\n"
            f"{value}\r\n".encode("utf-8")
        )
    for p in ref_paths:
        mime = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="style_references"; '
            f'filename="{p.name}"\r\n'
            f"Content-Type: {mime}\r\n"
            "\r\n".encode("utf-8")
            + p.read_bytes()
            + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    return body, f"multipart/form-data; boundary={boundary}"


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


def resolve_style_settings(
    book_dir: Path,
    model: str | None = None,
    style_id: str | None = None,
    no_style: bool = False,
) -> tuple[str, str | None, list[Path] | None]:
    """Resolve the style to use for generation.

    Priority:
    1. Saved style in ``style.json`` (reuse ``style_id``, no re-upload).
    2. Images in ``references/`` (upload as ``style_references`` each time).
    3. No style at all.

    When ``no_style`` is true, ``style.json`` and ``references/`` are ignored
    and generation runs without any style.

    Returns ``(resolved_model, resolved_style_id, reference_paths)``.
    """
    from .style import list_reference_images, load_style_id

    resolved_model = resolve_model(model)

    if no_style:
        return resolved_model, None, None

    saved_style_id = load_style_id(book_dir)
    reference_images: list[Path] = []

    if saved_style_id:
        resolved_style_id = saved_style_id
    else:
        reference_images = list_reference_images(book_dir)
        if reference_images and model is None and "RECRAFT_MODEL" not in os.environ:
            resolved_model = "recraftv4_styles"
        resolved_style_id = resolve_style_id(style_id)

    return resolved_model, resolved_style_id, reference_images or None


def auth_headers() -> dict:    return {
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
    style_reference_paths: list[Path] | None = None,
    style_match: str | None = None,
    quiet: bool = False,
    requests_log: list[dict] | None = None,
) -> Path | None:
    """Generate one image from one prompt; return the saved path or None.

    Shared by the batch ``generate`` command and ``kdp.py regenerate`` so a
    fixed page is produced with exactly the same settings as the original.

    ``style_reference_paths`` is an optional list of local image files; they
    are uploaded to Recraft as the ``style_references`` multipart parts.
    ``style_match`` is ``"flexible"`` (general vibe) or ``"precise"``
    (meticulous style following).

    When ``quiet`` is true the request is not sent to Recraft — it is
    serialized and appended to ``requests_log`` instead (for offline
    debugging via ``request.json``).
    """
    if not prompt or "[SUBJECT" in prompt:
        print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
        return None

    # Append no-solid-fills instruction to keep line art colorable.
    if no_solid_fills and name not in ("cover", "cover_back"):
        prompt = prompt + NO_SOLID_FILLS_INSTRUCTION

    resolved_upscale = resolve_upscale(upscale)
    body, content_type = build_payload(
        prompt,
        model=model,
        size=size,
        style_id=style_id,
        style_reference_paths=style_reference_paths,
        style_match=style_match if style_reference_paths else None,
    )

    if dry_run:
        ref_info = (
            f", style_refs={len(style_reference_paths) or 0}, "
            f"style_match={style_match}"
        ) if style_reference_paths else ""
        print(
            f"{name}: DRY RUN — would POST to {API_URL} "
            f"(model={model}, size={size}, upscale={resolved_upscale}"
            f"{ref_info}, {len(body)} bytes)"
        )
        return None

    # Quiet mode: serialize the request instead of sending it.
    if quiet or is_quiet():
        ref_names = [p.name for p in (style_reference_paths or [])]
        requests_log.append(
            {
                "page": name,
                "url": API_URL,
                "method": "POST",
                "headers": {
                    "Authorization": "Bearer <REDACTED>",
                    "Content-Type": content_type,
                },
                "body": body.decode("utf-8")
                if content_type == "application/json"
                else "<multipart>",
                "content_type": content_type,
                "style_reference_files": ref_names,
                "model": model,
                "size": size,
                "upscale": resolved_upscale,
            }
        )
        print(f"{name}: QUIET — request queued (not sent)")
        # Return a dummy destination so the caller can continue.
        return dest_dir / f"{name}.png"

    dest_dir.mkdir(parents=True, exist_ok=True)
    if headers is None:
        headers = auth_headers()
    headers["Content-Type"] = content_type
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
    quiet: bool = False,
    no_style: bool = False,
) -> int:
    """POST one Recraft request per prompt file and save results in input/.

    Returns the number of images generated and downloaded.

    Style handling: if ``style.json`` exists next to ``book.yaml`` its saved
    ``style_id`` is reused for every request (no per-request upload, no extra
    style creation charge). Otherwise, if ``references/`` contains images,
    they are uploaded as ``style_references`` on each request. When
    references are used and ``RECRAFT_MODEL`` is not set, the model switches
    to ``recraftv4_styles`` — Recraft's dedicated style-consistent model.

    When ``no_style`` is true, ``style.json`` and ``references/`` are ignored
    and generation runs without any style.

    When ``quiet`` is true (or QUIET=true env), requests are not sent to
    Recraft — they are serialized to ``<book_dir>/request.json`` for
    offline debugging.
    """
    quiet = quiet or is_quiet()
    resolved_model = resolve_model(model)
    resolved_size = resolve_size(
        width_in, height_in, aspect_ratio_hint, explicit=size
    )
    resolved_upscale = resolve_upscale(upscale)

    # Prefer a previously created style saved in style.json. Passing
    # style_id avoids re-uploading the reference on every request and skips
    # the per-request style creation charge. Only falls back to uploading
    # reference files directly when no saved style exists.
    resolved_model, resolved_style_id, reference_images = resolve_style_settings(
        book_dir, model=resolved_model, style_id=style_id, no_style=no_style
    )
    if reference_images:
        total_kb = sum(p.stat().st_size for p in reference_images) / 1024
        print(
            f"Using {len(reference_images)} style reference(s) from "
            f"references/ ({total_kb:.0f} KB total)"
            f" (model={resolved_model})"
        )
    elif resolved_style_id:
        print(
            f"Using saved style from style.json: {resolved_style_id}"
            f" (model={resolved_model})"
        )

    pages = select_pages(load_pages(book_dir, include_cover), start, limit)
    input_dir = book_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    headers = None if dry_run else auth_headers()

    # Collect requests in quiet mode so they can be written to request.json.
    requests_log: list[dict] = []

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
            style_reference_paths=reference_images or None,
            quiet=quiet,
            requests_log=requests_log,
        )
        if dest is not None:
            done += 1
            time.sleep(delay)

    # Write the queued requests to request.json for offline debugging.
    if quiet and requests_log:
        log_path = book_dir / "request.json"
        log_path.write_text(
            json.dumps(requests_log, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(
            f"QUIET — {len(requests_log)} request(s) written to {log_path}"
        )

    return done
