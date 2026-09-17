"""Discover, sort, hash and safely open source images. Never mutates originals."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, UnidentifiedImageError

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}

_NUM_RE = re.compile(r"(\d+)")


def natural_sort_key(path: Path) -> list:
    """1, 2, 3, 10 instead of 1, 10, 2. Splits on digit runs and compares
    numeric chunks as ints so any zero-padding or prefix scheme sorts the
    same deterministic way."""
    parts = _NUM_RE.split(path.name)
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def discover_images(input_dir: Path) -> list[Path]:
    files = [
        p
        for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    return sorted(files, key=natural_sort_key)


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class LoadedImage:
    path: Path
    image: Image.Image
    width: int
    height: int
    mode: str
    file_hash: str
    content_hash: str  # hash of decoded pixel content, for duplicate detection


class ImageDecodeError(Exception):
    def __init__(self, path: Path, reason: str):
        self.path = path
        self.reason = reason
        super().__init__(f"{path.name}: {reason}")


def safe_open(path: Path) -> LoadedImage:
    """Open + fully decode an image, raising ImageDecodeError on anything
    corrupted or unsupported. Never writes back to the source file."""
    try:
        with Image.open(path) as probe:
            probe.verify()
    except (UnidentifiedImageError, OSError, ValueError) as e:
        raise ImageDecodeError(path, f"Unable to decode image ({e})") from e

    try:
        img = Image.open(path)
        img.load()
    except (UnidentifiedImageError, OSError, ValueError) as e:
        raise ImageDecodeError(path, f"Unable to decode image ({e})") from e

    normalized = img.convert("RGBA") if "A" in img.mode else img.convert("RGB")
    content_hash = hashlib.sha256(normalized.tobytes()).hexdigest()

    return LoadedImage(
        path=path,
        image=img,
        width=img.width,
        height=img.height,
        mode=img.mode,
        file_hash=file_sha256(path),
        content_hash=content_hash,
    )
