"""Deterministic per-page image-generation prompt scaffolding.
 
Reads title/description/style/consistency/page_count from a book's config
and writes one prompt file per page into <book>/prompts/. No AI calls: each
file's entire content is a ready-to-paste-into-another-AI prompt with a
[SUBJECT] placeholder for a human (or an AI coding agent, per
skills/generate-page-prompts.md) to replace with page-specific content —
no headers, no comments, nothing but the prompt text itself.
"""
from __future__ import annotations

import re
from pathlib import Path

from .config import BookConfig

# ----------------------------------------------------------------------
# Monochrome sanitization
# ----------------------------------------------------------------------
# Keywords that indicate a monochrome style. If any of these appear in the
# `style` field, or if the book's `color_mode` is "grayscale", we strip color
# adjectives from the description to avoid contradictory prompts (e.g.
# "green scarf" when style is black-and-white line art).
_MONOCHROME_STYLE_INDICATORS = [
    "black-and-white",
    "line art",
    "no color",
    "grayscale",
    "monochrome",
]

def _sanitize_monochrome(text: str, style: str, color_mode: str) -> str:
    """Remove color words from `text` when `style` or `color_mode` indicate
    monochrome. Returns the sanitized string."""
    if not (style or color_mode):
        return text

    is_monochrome = any(indicator in style.lower() for indicator in _MONOCHROME_STYLE_INDICATORS) or color_mode == "grayscale"
    if not is_monochrome:
        return text

    # Remove common color words (case-insensitive). Keep "white" if you wish,
    # but for coloring books we typically want to strip all color references.
    color_pattern = r"\b(red|green|blue|yellow|orange|purple|pink|brown|gray|grey|black|white)\b"
    sanitized = re.sub(color_pattern, "", text, flags=re.I)
    # Clean up extra whitespace
    sanitized = re.sub(r"\s+", " ", sanitized).strip()
    return sanitized

_NUMBERED_PROMPT = re.compile(r"^(\d+)\.md$")


def _resolved_consistency(config: BookConfig) -> dict:
    """config.consistency with aspect_ratio auto-derived from trim_size
    when the user hasn't set one explicitly."""
    consistency = dict(config.consistency)
    if not consistency.get("aspect_ratio"):
        def fmt(n: float) -> str:
            return f"{n:g}"
        orientation = "portrait" if config.height_in >= config.width_in else "landscape"
        consistency["aspect_ratio"] = (
            f"{fmt(config.width_in)}:{fmt(config.height_in)} {orientation}"
        )
    return consistency


def _labeled(pairs: list[tuple[str, str]]) -> str:
    """One 'Label: value.' per line — image models parse a short labeled
    line more reliably than the same fact buried in a run-on paragraph."""
    return "\n".join(f"{label}: {value.strip().rstrip('.')}." for label, value in pairs if value and value.strip())


# The scaffolded [SUBJECT] placeholder is much shorter than the real
# subject text that eventually replaces it. Reserve room for that swap so
# a file that fits max_chars *now* still fits after a human/agent fills in
# the subject — trimming against len(placeholder) alone would leave a
# borderline file that goes back over the limit the moment a longer
# subject is typed in.
_SUBJECT_LENGTH_RESERVE = 120


def _fit_to_budget(prefix: str, body: str, max_chars: int) -> str:
    """prefix + body, trimmed to fit max_chars total (0 disables the cap),
    with headroom reserved for the final [SUBJECT] text. Trims from the end
    of body at a word boundary — body's labels are ordered
    least-essential-last (Style last), so this drops the generic style
    boilerplate before ever touching the subject or theme."""
    if not max_chars:
        return f"{prefix}{body}\n"
    budget = max(max_chars - len(prefix) - _SUBJECT_LENGTH_RESERVE - 1, 0)  # -1 for the trailing newline
    if len(body) > budget:
        cut = body[:budget]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        body = cut.rstrip(" ,;:.")
    return f"{prefix}{body}\n"


def render_prompt(
    title: str,
    description: str,
    style: str,
    consistency: dict | None = None,
    max_chars: int = 1000,
) -> str:
    consistency = consistency or {}
    theme = description.strip() or title
    body = _labeled([
        ("Theme", theme),
        ("Character style", consistency.get("character_style", "")),
        ("Line style", consistency.get("line_style", "")),
        ("Complexity", consistency.get("complexity", "")),
        ("Target audience", consistency.get("target_age", "")),
        ("Aspect ratio", consistency.get("aspect_ratio", "")),
        ("Style", style),
    ])
    prefix = "[SUBJECT — a specific scene or character idea for this page].\n"
    return _fit_to_budget(prefix, body, max_chars)


def render_cover_prompt(
    title: str,
    description: str,
    cover_style: str,
    consistency: dict | None = None,
    max_chars: int = 1000,
) -> str:
    consistency = consistency or {}
    theme = description.strip() or title
    body = _labeled([
        ("Theme", theme),
        ("Character style", consistency.get("character_style", "")),
        ("Complexity", consistency.get("complexity", "")),
        ("Target audience", consistency.get("target_age", "")),
        ("Aspect ratio", consistency.get("aspect_ratio", "")),
        # The title is drawn on by kdp.py build (see src/cover.py), so the
        # artwork must leave room for it and must never try to spell words.
        ("Layout", "keep the top area clear and uncluttered for the book title to be added later; no words, letters or numbers anywhere in the artwork"),
        ("Style", cover_style),
    ])
    prefix = (
        "[SUBJECT — a front-cover illustration concept: the book's main "
        "character(s) and theme, composed for a book cover].\n"
    )
    return _fit_to_budget(prefix, body, max_chars)


def generate_prompts(book_dir: Path, config: BookConfig, force: bool = False) -> tuple[int, int, int]:
    """Writes prompts/001.md .. NNN.md (page_count.max of them). Never
    overwrites a file that already exists unless force=True, so page-specific
    edits survive a rerun. Returns (created, skipped, total)."""
    prompts_dir = book_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)

    consistency = _resolved_consistency(config)
    total = config.page_count_max
    digits = max(3, len(str(total)))

    # If the page count shrank, --force must also drop numbered prompt files
    # beyond the new total — otherwise they linger and generate/build flag a
    # prompt-count mismatch. Non-numbered files (notes, cover.md) are kept.
    if force:
        for path in prompts_dir.glob("*.md"):
            match = _NUMBERED_PROMPT.match(path.name)
            if match and int(match.group(1)) > total:
                path.unlink()

    created = skipped = 0

    # Sanitize description (and title) for monochrome styles to avoid contradictory
    # color references (e.g., "green scarf" when style is black-and-white line art).
    description = _sanitize_monochrome(config.description, config.style, config.color_mode)
    title = _sanitize_monochrome(config.title, config.style, config.color_mode)

    for i in range(1, total + 1):
        path = prompts_dir / f"{i:0{digits}d}.md"
        if path.exists() and not force:
            skipped += 1
            continue
        path.write_text(
            render_prompt(
                title, description, config.style, consistency, config.prompt_max_chars
            ),
            encoding="utf-8",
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

    consistency = _resolved_consistency(config)
    path.write_text(
        render_cover_prompt(
            config.title, config.description, config.cover_style, consistency, config.prompt_max_chars
        ),
        encoding="utf-8",
    )
    return "created"


def generate_cover_back_prompt(book_dir: Path, config: BookConfig, force: bool = False) -> str | None:
    """Writes prompts/cover_back.md if this book has a cover configured.
    Returns "created", "skipped" (already existed), or None if no cover is set."""
    if not config.cover_filename:
        return None

    prompts_dir = book_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    path = prompts_dir / "cover_back.md"

    if path.exists() and not force:
        return "skipped"

    consistency = _resolved_consistency(config)
    # Build a back-cover prompt: similar to front but without title space
    # and with the layout instruction adapted for the back cover.
    # Note: No [SUBJECT prefix - the recraft module checks for it and skips
    # prompts that contain it as a placeholder indicator.
    theme = (config.description or config.title).strip()
    body = _labeled([
        ("Theme", theme),
        ("Character style", consistency.get("character_style", "")),
        ("Complexity", consistency.get("complexity", "")),
        ("Target audience", consistency.get("target_age", "")),
        ("Aspect ratio", consistency.get("aspect_ratio", "")),
        ("Layout", "keep the artwork full-bleed to the edges; no words, letters or numbers anywhere"),
        ("Style", config.cover_style),
    ])
    # Write the body directly - no [SUBJECT] prefix since the recraft module
    # checks for "[SUBJECT" in the prompt and skips prompts that contain it.
    return path.write_text(
        body + "\n",
        encoding="utf-8",
    )
