"""Download a generated image from a provider's temporary URL.

Recraft and Firefly both return short-lived URLs whose path often has no
useful extension, so the local filename's extension comes from the response
Content-Type instead.
"""
from __future__ import annotations

import mimetypes
import urllib.request
from pathlib import Path

from PIL import Image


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


def force_monochrome(path: Path, *, threshold: int = 170) -> Path:
    """Replace an image with pure black/white pixels, in place.

    Image generators occasionally add color even when a prompt says otherwise.
    This makes a source page unambiguously a coloring page before it reaches
    input/. ``threshold`` follows the same 0-255 scale as line_art.threshold.
    """
    with Image.open(path) as image:
        gray = image.convert("L").point(
            lambda value: 255 if value >= threshold else 0
        )
        mono = gray.convert("1")
        dest = path.with_suffix(".png")
        mono.save(dest, format="PNG")
    if dest != path:
        path.unlink(missing_ok=True)
    return dest
