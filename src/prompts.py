"""Deterministic per-page image-generation prompt scaffolding.

Reads title/description/style/page_count from a book's config and writes
one prompt file per page into <book>/prompts/. No AI calls: each file's
entire content is a ready-to-paste-into-another-AI prompt with a [SUBJECT]
placeholder for a human (or an AI coding agent, per
skills/generate-page-prompts.md) to replace with page-specific content —
no headers, no comments, nothing but the prompt text itself.
"""
from __future__ import annotations

from pathlib import Path

from .config import BookConfig


def render_prompt(title: str, description: str, style: str) -> str:
    theme = description.strip() or title
    return (
        f"[SUBJECT — a specific scene or character idea for this page], "
        f"in the theme of \"{theme}\". {style}\n"
    )


def render_cover_prompt(title: str, description: str, cover_style: str) -> str:
    theme = description.strip() or title
    return (
        f"[SUBJECT — a front-cover illustration concept: the book's main "
        f"character(s) and theme, composed for a book cover], "
        f"in the theme of \"{theme}\". {cover_style}\n"
    )


def generate_prompts(book_dir: Path, config: BookConfig, force: bool = False) -> tuple[int, int, int]:
    """Writes prompts/001.md .. NNN.md (page_count.max of them). Never
    overwrites a file that already exists unless force=True, so page-specific
    edits survive a rerun. Returns (created, skipped, total)."""
    prompts_dir = book_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)

    total = config.page_count_max
    digits = max(3, len(str(total)))
    created = skipped = 0

    for i in range(1, total + 1):
        path = prompts_dir / f"{i:0{digits}d}.md"
        if path.exists() and not force:
            skipped += 1
            continue
        path.write_text(
            render_prompt(config.title, config.description, config.style), encoding="utf-8"
        )
        created += 1

    return created, skipped, total


def generate_cover_prompt(book_dir: Path, config: BookConfig, force: bool = False) -> str | None:
    """Writes prompts/cover.md if this book has a cover configured. Returns
    "created", "skipped" (already existed), or None if no cover is set."""
    if not config.cover_filename:
        return None

    prompts_dir = book_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    path = prompts_dir / "cover.md"

    if path.exists() and not force:
        return "skipped"

    path.write_text(
        render_cover_prompt(config.title, config.description, config.cover_style),
        encoding="utf-8",
    )
    return "created"
