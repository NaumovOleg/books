"""Batch text-to-image generation via Adobe's official Firefly Services API
(OAuth2 client-credentials + the synchronous v3 images/generate endpoint —
https://developer.adobe.com/firefly-services/docs/firefly-api/). Unlike
colorbliss.py this is a documented, stable API: no browser-captured cookie,
no deployment-hash that breaks on redeploy. Credentials come from a Firefly
Services project in the Adobe Developer Console and are read from the
environment (.env), never hardcoded.
"""
from __future__ import annotations

import json
import mimetypes
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .pagefiles import load_pages, select_pages

IMS_TOKEN_URL = "https://ims-na1.adobelogin.com/ims/token/v3"
GENERATE_URL = "https://firefly-api.adobe.io/v3/images/generate"
SCOPE = "openid,AdobeID,session,additional_info,read_organizations,firefly_api,ff_apis"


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


def _download(url: str, dest: Path) -> Path:
    with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as resp:
        content_type = resp.headers.get("Content-Type", "image/png").split(";")[0].strip()
        data = resp.read()
    ext = mimetypes.guess_extension(content_type) or ".png"
    if ext == ".jpe":
        ext = ".jpg"
    dest = dest.with_suffix(ext)
    dest.write_bytes(data)
    return dest


def generate_book(
    book_dir: Path,
    *,
    delay: float = 2.0,
    start: int = 1,
    limit: int | None = None,
    include_cover: bool = True,
    dry_run: bool = False,
) -> int:
    """POSTs one Firefly generate request per prompt file and downloads the
    result straight into book_dir/input/<page>.<ext> — the folder
    `kdp.py build` reads from, named to match so page order is preserved.
    Returns the number of images generated and saved."""
    content_class = os.environ.get("FIREFLY_CONTENT_CLASS", "art")
    size = _image_size()

    pages = select_pages(load_pages(book_dir, include_cover), start, limit)
    input_dir = book_dir / "input"
    input_dir.mkdir(parents=True, exist_ok=True)

    headers = None
    if not dry_run:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "x-api-key": os.environ["FIREFLY_CLIENT_ID"],
            "Authorization": f"Bearer {get_access_token()}",
        }

    done = 0
    for name, prompt in pages:
        if not prompt or "[SUBJECT" in prompt:
            print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
            continue

        payload = {"prompt": prompt, "size": size, "contentClass": content_class}

        if dry_run:
            print(f"{name}: DRY RUN — would POST to {GENERATE_URL} ({len(json.dumps(payload))} bytes)")
            continue

        req = urllib.request.Request(
            GENERATE_URL, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                response = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            print(f"{name}: HTTP {e.code} — {e.read().decode('utf-8', errors='replace')}")
            if e.code == 401:
                print("Token rejected — check FIREFLY_CLIENT_ID/SECRET and rerun with --start to resume.")
                break
            continue

        dest = _download(_extract_image_url(response), input_dir / f"{name}.png")
        print(f"{name}: saved -> {dest}")
        done += 1

        time.sleep(delay)

    return done
