"""Batch text-to-image generation via Adobe's official Firefly Services API
(OAuth2 client-credentials + the synchronous v3 images/generate endpoint —
https://developer.adobe.com/firefly-services/docs/firefly-api/). A documented,
stable API: credentials come from a Firefly Services project in the Adobe
Developer Console and are read from the environment (.env), never hardcoded.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .download import download_image
from .pagefiles import load_pages, select_pages

IMS_TOKEN_URL = "https://ims-na1.adobelogin.com/ims/token/v3"
GENERATE_URL = "https://firefly-api.adobe.io/v3/images/generate"
SCOPE = "openid,AdobeID,session,additional_info,read_organizations,firefly_api,ff_apis"

NO_SOLID_FILLS_INSTRUCTION = (
    "\n\nCRITICAL: pure black-and-white line art ONLY. "
    "Black is for thin outlines and fine details ONLY — NEVER fill large areas, "
    "shapes, or backgrounds solid black. All interiors and backgrounds stay "
    "pure white so a child can color them in. No solid black fills, no silhouettes, "
    "no heavy black patches."
)


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit(
            f"Missing required env var {name}. Copy .env.example to .env and "
            f"fill in your Adobe Developer Console Firefly Services credentials."
        )
    return value


def get_access_token() -> str:
    body = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": _require_env("FIREFLY_CLIENT_ID"),
        "client_secret": _require_env("FIREFLY_CLIENT_SECRET"),
        "scope": SCOPE,
    }).encode("utf-8")
    req = urllib.request.Request(
        IMS_TOKEN_URL, data=body, method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["access_token"]


def _image_size() -> dict:
    return {
        "width": int(os.environ.get("FIREFLY_IMAGE_WIDTH", 2048)),
        "height": int(os.environ.get("FIREFLY_IMAGE_HEIGHT", 2048)),
    }


def _extract_image_url(response: dict) -> str:
    image = response["outputs"][0]["image"]
    url = image.get("url") or image.get("presignedUrl")
    if not url:
        raise ValueError(f"No image URL in Firefly response: {response}")
    return url


def auth_headers() -> dict:
    return {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "x-api-key": os.environ["FIREFLY_CLIENT_ID"],
        "Authorization": f"Bearer {get_access_token()}",
    }


def generate_one(
    name: str,
    prompt: str,
    dest_dir: Path,
    *,
    headers: dict | None = None,
    dry_run: bool = False,
    no_solid_fills: bool = True,
) -> Path | None:
    """Generate one image from one prompt; return the saved path or None.

    Shared by the batch ``generate`` command and ``kdp.py regenerate``.
    """
    if not prompt or "[SUBJECT" in prompt:
        print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
        return None

    if no_solid_fills and name not in ("cover", "cover_back"):
        prompt = prompt + NO_SOLID_FILLS_INSTRUCTION

    payload = {
        "prompt": prompt,
        "size": _image_size(),
        "contentClass": os.environ.get("FIREFLY_CONTENT_CLASS", "art"),
    }

    if dry_run:
        print(
            f"{name}: DRY RUN — would POST to {GENERATE_URL} "
            f"({len(json.dumps(payload))} bytes)"
        )
        return None

    dest_dir.mkdir(parents=True, exist_ok=True)
    if headers is None:
        headers = auth_headers()
    req = urllib.request.Request(
        GENERATE_URL, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            response = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"{name}: HTTP {e.code} — {e.read().decode('utf-8', errors='replace')}")
        if e.code == 401:
            print("Token rejected — check FIREFLY_CLIENT_ID/SECRET.")
        return None
    except urllib.error.URLError as e:
        print(f"{name}: network error — {e.reason}")
        return None

    try:
        dest = download_image(_extract_image_url(response), dest_dir / f"{name}.png")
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
    no_solid_fills: bool = True,
    skip_existing: bool = True,
) -> int:
    """POSTs one Firefly generate request per prompt file and downloads the
    result straight into book_dir/input/<page>.<ext> — the folder
    `kdp.py build` reads from, named to match so page order is preserved.
    Returns the number of images generated and saved."""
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
        dest = generate_one(name, prompt, input_dir, headers=headers, dry_run=dry_run, no_solid_fills=no_solid_fills)
        if dest is not None:
            done += 1
            time.sleep(delay)

    return done
