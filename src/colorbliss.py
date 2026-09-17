"""Sends each page prompt to colorbliss.com's folder-generate endpoint.

This is not a public API — it's the Next.js server action the colorbliss.com
dashboard itself calls. The session cookie, next-action hash, and
x-deployment-id all come from a real logged-in browser request (DevTools ->
Network -> the folder POST -> Copy) and rotate: the cookie expires hourly,
the other two change on every colorbliss redeploy. None of that belongs in
git, so it's read from the environment at call time, never hardcoded.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from .pagefiles import load_pages, select_pages

GENERATE_URL_TMPL = "https://colorbliss.com/dashboard/folders/{slug}"

# Fields observed constant across a capture; only prompt/email/userId/
# dimension/folderId vary per request.
FIXED_FIELDS = {
    "numImages": 1,
    "autoUpscale": False,
    "style": "default",
    "promptImproverEnabled": True,
    "type": "text",
    "quality": "default",
    "characterIds": [],
    "characterQuality": "$undefined",
    "customRecraftStyleId": "$undefined",
    "customStyleDescription": "$undefined",
    "framePreset": "none",
}

REQUIRED_ENV = (
    "COLORBLISS_COOKIE",
    "COLORBLISS_USER_ID",
    "COLORBLISS_EMAIL",
    "COLORBLISS_NEXT_ACTION",
    "COLORBLISS_DEPLOYMENT_ID",
    "COLORBLISS_ROUTER_STATE_TREE",
)


class MissingEnvError(SystemExit):
    pass


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise MissingEnvError(
            f"Missing required env var {name}. Capture a fresh request from "
            f"DevTools (Network tab -> the folder POST -> Copy) and export "
            f"it — see `python kdp.py generate --help`."
        )
    return value


def _build_payload(prompt: str, email: str, user_id: str, dimension: str, folder_id: str) -> dict:
    return {
        "prompt": prompt,
        "email": email,
        "userId": user_id,
        "dimension": dimension,
        **FIXED_FIELDS,
        "folderId": folder_id,
    }


def _headers(url: str) -> dict:
    return {
        "accept": "text/x-component",
        "content-type": "text/plain;charset=UTF-8",
        "cookie": _require_env("COLORBLISS_COOKIE"),
        "next-action": _require_env("COLORBLISS_NEXT_ACTION"),
        "next-router-state-tree": _require_env("COLORBLISS_ROUTER_STATE_TREE"),
        "origin": "https://colorbliss.com",
        "referer": url,
        "user-agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
        ),
        "x-deployment-id": _require_env("COLORBLISS_DEPLOYMENT_ID"),
    }


def generate_book(
    book_dir: Path,
    *,
    folder_id: str,
    folder_slug: str,
    dimension: str = "3:4",
    delay: float = 5.0,
    start: int = 1,
    limit: int | None = None,
    include_cover: bool = True,
    dry_run: bool = False,
) -> int:
    """POSTs one generation request per prompt file. Writes each raw response
    (the format is an undocumented React Server Component stream, not JSON)
    to work/colorbliss_responses/<page>.txt for inspection. Returns the
    number of requests actually sent."""
    for name in REQUIRED_ENV:
        _require_env(name)
    email = os.environ["COLORBLISS_EMAIL"]
    user_id = os.environ["COLORBLISS_USER_ID"]

    pages = select_pages(load_pages(book_dir, include_cover), start, limit)
    responses_dir = book_dir / "work" / "colorbliss_responses"
    responses_dir.mkdir(parents=True, exist_ok=True)

    url = GENERATE_URL_TMPL.format(slug=folder_slug)
    headers = _headers(url)

    sent = 0
    for name, prompt in pages:
        if not prompt or "[SUBJECT" in prompt:
            print(f"{name}: skipped (empty or unfilled [SUBJECT] placeholder)")
            continue

        body = json.dumps([_build_payload(prompt, email, user_id, dimension, folder_id)]).encode("utf-8")

        if dry_run:
            print(f"{name}: DRY RUN — would POST {len(body)} bytes to {url}")
            continue

        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                status = resp.status
                text = resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            status = e.code
            text = e.read().decode("utf-8", errors="replace")

        out_path = responses_dir / f"{name}.txt"
        out_path.write_text(text, encoding="utf-8")
        print(f"{name}: HTTP {status} ({len(text)} bytes) -> {out_path}")
        sent += 1

        if status in (401, 403):
            print("Auth rejected — cookie likely expired. Grab a fresh one from "
                  "DevTools and rerun with --start to resume.")
            break

        time.sleep(delay)

    return sent
