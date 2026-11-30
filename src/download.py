"""Download a generated image from a provider's temporary URL.

Recraft and Firefly both return short-lived URLs whose path often has no
useful extension, so the local filename's extension comes from the response
Content-Type instead.
"""
from __future__ import annotations

import mimetypes
import urllib.request
from pathlib import Path


def download_image(url: str, dest: Path, *, timeout: int = 120) -> Path:
    """Fetch ``url`` and write it next to ``dest`` with the right extension.

    Returns the actual path written (``dest`` with its suffix replaced).
    """
    with urllib.request.urlopen(urllib.request.Request(url), timeout=timeout) as resp:
        content_type = resp.headers.get("Content-Type", "image/png").split(";")[0].strip()
        data = resp.read()
    ext = mimetypes.guess_extension(content_type) or ".png"
    if ext == ".jpe":
        ext = ".jpg"
    dest = dest.with_suffix(ext)
    dest.write_bytes(data)
    return dest
