"""Create and manage Recraft custom styles from a book's ``references/`` folder.

Every image in ``books/<name>/references/`` is uploaded to Recraft's
``/v1/styles`` endpoint as a style reference. The response (including the
style ``id`` and the list of reference files) is saved to ``style.json`` next
to ``book.yaml``. Later ``generate``/``regenerate`` requests pass that
``style_id`` instead of re-uploading the images — this avoids the per-request
style creation charge ($0.005 per image) and keeps every page in one art style.

Only the optional ``kdp.py create-style`` command touches this; the
build/validate pipeline stays offline and deterministic.
"""
from __future__ import annotations

import json
import mimetypes
import urllib.error
import urllib.request
from pathlib import Path

from .recraft import STYLE_URL, auth_headers, require_token

STYLE_JSON_FILENAME = "style.json"
REFERENCES_DIRNAME = "references"

# Recraft accepts up to 10 reference images, total <= 64 MB, each <= 20 MB.
MAX_REFERENCES = 10
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_PER_FILE_BYTES = 20 * 1024 * 1024


def references_dir(book_dir: Path) -> Path:
    """Folder where the user drops style-reference images for this book."""
    return book_dir / REFERENCES_DIRNAME


def style_json_path(book_dir: Path) -> Path:
    """Path to the saved style response (next to book.yaml)."""
    return book_dir / STYLE_JSON_FILENAME


def load_style_id(book_dir: Path) -> str | None:
    """Return the saved style id from ``style.json`` if it exists."""
    path = style_json_path(book_dir)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    if isinstance(data, dict) and data.get("id"):
        return str(data["id"])
    return None


def list_reference_images(book_dir: Path) -> list[Path]:
    """Return sorted reference images from ``references/``."""
    ref_dir = references_dir(book_dir)
    if not ref_dir.exists():
        return []
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    images = [
        p for p in ref_dir.iterdir()
        if p.is_file() and p.suffix.lower() in exts
    ]
    return sorted(images, key=lambda p: p.name)


def create_style(
    book_dir: Path,
    *,
    model: str = "recraftv4_styles",
    match: str = "flexible",
) -> dict:
    """POST every image in ``references/`` to Recraft's ``/v1/styles`` endpoint.

    Saves the full response (including the style ``id``) to
    ``style.json`` next to ``book.yaml`` and returns it.
    """
    images = list_reference_images(book_dir)
    if not images:
        raise SystemExit(
            f"No reference images found in {references_dir(book_dir)}. "
            f"Drop PNG/JPG/WEBP files there and try again."
        )
    if len(images) > MAX_REFERENCES:
        raise SystemExit(
            f"Too many reference images ({len(images)}). Recraft accepts "
            f"at most {MAX_REFERENCES}."
        )
    total = sum(p.stat().st_size for p in images)
    if total > MAX_TOTAL_BYTES:
        raise SystemExit(
            f"Reference images total {total / 1024 / 1024:.1f} MB; Recraft "
            f"limit is {MAX_TOTAL_BYTES / 1024 / 1024:.0f} MB."
        )
    for p in images:
        if p.stat().st_size > MAX_PER_FILE_BYTES:
            raise SystemExit(
                f"{p.name} is {p.stat().st_size / 1024 / 1024:.1f} MB; Recraft "
                f"limit is {MAX_PER_FILE_BYTES / 1024 / 1024:.0f} MB per file."
            )

    token = require_token()
    boundary = "----RecraftKDPStyleBoundary"
    parts: list[bytes] = []
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="model"\r\n'
        "\r\n"
        f"{model}\r\n".encode("utf-8")
    )
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="match"\r\n'
        "\r\n"
        f"{match}\r\n".encode("utf-8")
    )
    for p in images:
        mime = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="files"; '
            f'filename="{p.name}"\r\n'
            f"Content-Type: {mime}\r\n"
            "\r\n".encode("utf-8")
            + p.read_bytes()
            + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    headers = {
        "Authorization": f"Bearer {require_token()}",
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Accept": "application/json",
    }

    req = urllib.request.Request(STYLE_URL, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            response = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise SystemExit(
            f"Create style HTTP {e.code} — {detail}"
        ) from None
    except urllib.error.URLError as e:
        raise SystemExit(f"Create style network error — {e.reason}") from None

    # Record which reference files produced this style, so we can detect when
    # the user adds/removes references and needs to re-create the style.
    response["_references"] = [p.name for p in images]
    style_json_path(book_dir).write_text(
        json.dumps(response, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return response
