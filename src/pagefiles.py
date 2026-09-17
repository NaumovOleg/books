"""Shared helpers for iterating a book's prompts/*.md files, used by any
script that sends prompts off to an image generator (colorbliss.py,
firefly.py)."""
from __future__ import annotations

from pathlib import Path


def load_pages(book_dir: Path, include_cover: bool = True) -> list[tuple[str, str]]:
    prompts_dir = book_dir / "prompts"
    paths = sorted(prompts_dir.glob("*.md"))
    if not include_cover:
        paths = [p for p in paths if p.stem != "cover"]
    return [(p.stem, p.read_text(encoding="utf-8").strip()) for p in paths]


def select_pages(
    pages: list[tuple[str, str]], start: int = 1, limit: int | None = None
) -> list[tuple[str, str]]:
    selected = pages[max(start - 1, 0):]
    return selected[:limit] if limit is not None else selected
