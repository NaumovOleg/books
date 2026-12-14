"""Deterministic per-page image-generation prompt scaffolding.

Reads title/description/style/consistency/page_count from a book's config
and writes one prompt file per page into <book>/prompts/. No AI calls: each
file's entire content is a ready-to-paste-into-another-AI prompt with a
[SUBJECT] placeholder for a human (or an AI coding agent, per
skills/generate-page-prompts.md) to replace with page-specific content —
no headers, no comments, nothing but the prompt text itself.

Prompt quality is driven by book.yaml options:
  * generate.prompt_anatomy_guardrails  — correct anatomy (two hands, proper
    fingers/toes, no extra limbs, no distorted faces) to prevent artifacts.
  * generate.prompt_quality_boost       — quality keywords (clean bold closed
    outlines, crisp line art, etc.).
  * generate.prompt_negative            — optional negative prompt text.
  * generate.no_solid_fills             — outlines only, no solid black fills.
  * generate.monochrome / color_mode    — black-and-white vs full color.
  * line_art.closed_outlines            — require closed outlines (no gaps).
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


def _fit_to_budget(prefix: str, body: str, max_chars: int, subject_reserve: int = 0) -> str:
    """prefix + body, trimmed to fit max_chars total (0 disables the cap).

    When scaffolding (subject unknown) pass ``subject_reserve`` so a file
    that fits now still fits after a longer subject is typed in. When the
    subject is already known pass 0 — its exact length is already in
    ``prefix``. Trims from the end of body at a word boundary — body's
    labels are ordered least-essential-last (Style, Negative go last), so
    this drops the generic style boilerplate before ever touching the
    subject or theme."""
    if not max_chars:
        return f"{prefix}{body}\n"
    budget = max(max_chars - len(prefix) - subject_reserve - 1, 0)  # -1 for the trailing newline
    if len(body) > budget:
        cut = body[:budget]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        body = cut.rstrip(" ,;:.")
    return f"{prefix}{body}\n"


# ----------------------------------------------------------------------
# Prompt body sections
# ----------------------------------------------------------------------

def _technical_section(quality_boost: bool, closed_outlines: bool) -> str:
    """Technical line-art requirements for coloring pages."""
    parts: list[str] = []
    if quality_boost:
        parts.append("clean bold closed outlines")
    if closed_outlines:
        parts.append("no gaps in linework")
    parts.append("pure white background")
    parts.append("centered composition")
    parts.append("fills whole page except margins")
    parts.append("coloring book page")
    parts.append("kid-friendly")
    return ", ".join(parts) + "."


def _anatomy_section() -> str:
    """Anatomy guardrails to prevent artifacts like extra hands or fingers."""
    return (
        "correct anatomy — exactly two hands, proper fingers and toes, "
        "no extra limbs, no distorted faces, no merged body parts."
    )


def _fills_section(no_solid_fills: bool) -> str:
    """Fill rules — depends on whether solid black fills are enabled."""
    if no_solid_fills:
        return "outlines only — no solid black fills, no silhouettes; all interiors stay white and colorable."
    return "filled areas allowed; black shapes and silhouettes permitted."


def _color_section(color_mode: str) -> str:
    """Color rules — depends on the book's color_mode."""
    if color_mode == "grayscale":
        return "black-and-white line art only — no color, no gradients, no shading."
    return "full color illustration."


def _negative_section() -> str:
    """Things that must never appear in a coloring-page image."""
    return "no text, no watermark, no signature, no logo, no frame, no border."


def render_prompt(
    title: str,
    description: str,
    style: str,
    consistency: dict | None = None,
    max_chars: int = 1000,
    *,
    anatomy_guardrails: bool = True,
    quality_boost: bool = True,
    negative_prompt: str = "",
    no_solid_fills: bool = True,
    color_mode: str = "grayscale",
    closed_outlines: bool = True,
    subject: str | None = None,
) -> str:
    """Render one scaffolded page prompt with a [SUBJECT] placeholder.

    When ``subject`` is supplied it is used verbatim as the first line
    instead of the placeholder — this lets a single JSON response covering
    the whole book fill every page at once while the boilerplate (Theme,
    Style, Technical, …) stays deterministic.

    The body is ordered least-essential-last so trimming (when over
    max_chars) drops the generic Style/Negative boilerplate before the
    subject or theme.
    """
    consistency = consistency or {}
    theme = description.strip() or title

    # Order matters: _fit_to_budget trims from the END of body, so the most
    # important quality constraints (Theme, Style, Technical, Anatomy, Fills,
    # Color, Negative) come FIRST, and the least-essential consistency hints
    # come LAST — they get trimmed first when a prompt is over the cap.
    pairs: list[tuple[str, str]] = [
        ("Theme", theme),
        ("Style", style),
        ("Technical", _technical_section(quality_boost=quality_boost, closed_outlines=closed_outlines)),
    ]

    if anatomy_guardrails:
        pairs.append(("Anatomy", _anatomy_section()))
    pairs.append(("Fills", _fills_section(no_solid_fills)))
    pairs.append(("Color", _color_section(color_mode)))
    pairs.append(("Negative", _negative_section()))

    if negative_prompt:
        pairs.append(("Negative prompt", negative_prompt))

    # Least essential — trimmed first if over budget.
    for label, key in (
        ("Character style", "character_style"),
        ("Line style", "line_style"),
        ("Complexity", "complexity"),
        ("Target audience", "target_age"),
        ("Aspect ratio", "aspect_ratio"),
    ):
        value = consistency.get(key, "")
        if value:
            pairs.append((label, value))

    body = _labeled(pairs)
    if subject is not None and subject.strip():
        # A concrete subject was supplied (e.g. filled in from a JSON
        # response). Use it verbatim as the first line and add no extra
        # headroom — its exact length is already in ``prefix``.
        prefix = f"{subject.strip().rstrip('. ')}.\n"
        subject_reserve = 0
    else:
        prefix = "[SUBJECT — a specific scene or character idea for this page].\n"
        subject_reserve = _SUBJECT_LENGTH_RESERVE
    return _fit_to_budget(prefix, body, max_chars, subject_reserve=subject_reserve)


def _cover_title_section(title: str, cover_title_style: str) -> str:
    """Instructions for rendering the book title stylized on the cover."""
    style_hint = f" in a {cover_title_style} style" if cover_title_style else ""
    return (
        f'include the book title "{title}" rendered as stylized, beautiful '
        f'typography on the cover{style_hint}. The title should be the main '
        f'focal point, large and clearly readable at thumbnail size. Integrate '
        f'the lettering into the illustration so it looks like part of the '
        f'artwork, not a sticker on top.'
    )


def _cover_negative_section(cover_title_text: bool) -> str:
    """Negative constraints for cover — omits 'no text' when title is rendered on cover."""
    base = "no watermark, no signature, no logo, no frame, no border."
    if cover_title_text:
        return base
    return "no text, " + base


def render_cover_prompt(
    title: str,
    description: str,
    cover_style: str,
    consistency: dict | None = None,
    max_chars: int = 1000,
    *,
    anatomy_guardrails: bool = True,
    quality_boost: bool = True,
    negative_prompt: str = "",
    cover_title_text: bool = False,
    cover_title_style: str = "",
    subject: str | None = None,
) -> str:
    """Render the front-cover scaffolded prompt.

    When ``subject`` is supplied it is used verbatim as the first line
    instead of the placeholder.

    Covers are full color and more polished than interior pages. When
    cover_title_text is True, the prompt asks the image generator to draw the
    book title stylized on the cover art. When False (default), the cover is
    generated without words and kdp.py build draws the title deterministically
    via cover_text (reliable spelling).
    """
    consistency = consistency or {}
    theme = description.strip() or title

    # Order matters: most important constraints first, least essential last.
    pairs: list[tuple[str, str]] = [
        ("Theme", theme),
        ("Style", cover_style),
        ("Technical", "polished full-color children's book cover illustration, inviting, sellable at thumbnail size, centered main character(s)."),
    ]

    if anatomy_guardrails:
        pairs.append(("Anatomy", _anatomy_section()))

    if cover_title_text:
        pairs.append(("Title", _cover_title_section(title, cover_title_style)))
        pairs.append(("Layout", "compose the artwork so the stylized title is the main focal point; leave visual breathing room around the lettering"))
    else:
        pairs.append(("Layout", "keep the top area clear and uncluttered for the book title to be added later; no words, letters or numbers anywhere in the artwork"))

    pairs.append(("Negative", _cover_negative_section(cover_title_text)))

    if negative_prompt:
        pairs.append(("Negative prompt", negative_prompt))

    # Least essential — trimmed first if over budget.
    for label, key in (
        ("Character style", "character_style"),
        ("Complexity", "complexity"),
        ("Target audience", "target_age"),
        ("Aspect ratio", "aspect_ratio"),
    ):
        value = consistency.get(key, "")
        if value:
            pairs.append((label, value))

    body = _labeled(pairs)
    if subject is not None and subject.strip():
        prefix = f"{subject.strip().rstrip('. ')}.\n"
        subject_reserve = 0
    else:
        prefix = (
            "[SUBJECT — a front-cover illustration concept: the book's main "
            "character(s) and theme, composed for a book cover].\n"
        )
        subject_reserve = _SUBJECT_LENGTH_RESERVE
    return _fit_to_budget(prefix, body, max_chars, subject_reserve=subject_reserve)


def _prompt_render_kwargs(config: BookConfig) -> dict:
    """Prompt-quality flags derived from book.yaml (shared by scaffold and
    regenerate paths so both produce identical boilerplate)."""
    return dict(
        anatomy_guardrails=bool(config.prompt_anatomy_guardrails),
        quality_boost=bool(config.prompt_quality_boost),
        negative_prompt=str(config.prompt_negative),
        no_solid_fills=bool(config.generate.get("no_solid_fills", True)),
        color_mode=config.color_mode,
        closed_outlines=bool(config.line_art.get("closed_outlines", True)),
    )


def write_prompts(
    book_dir: Path,
    config: BookConfig,
    page_subjects: dict[int, str] | None = None,
    force: bool = False,
) -> tuple[int, int, int]:
    """Writes prompts/001.md .. NNN.md (page_count.max of them).

    When ``page_subjects`` is given, each page's subject is filled in
    verbatim — e.g. from a single JSON response that covers the whole book
    at once. Otherwise a ``[SUBJECT — …]`` placeholder is written, which a
    human or agent later replaces per skills/generate-page-prompts.md.

    Never overwrites a file that already exists unless force=True, so
    page-specific edits survive a rerun. Returns (created, skipped, total).
    """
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

    render_kwargs = _prompt_render_kwargs(config)

    for i in range(1, total + 1):
        path = prompts_dir / f"{i:0{digits}d}.md"
        if path.exists() and not force:
            skipped += 1
            continue
        subject = (page_subjects or {}).get(i)
        path.write_text(
            render_prompt(
                title,
                description,
                config.style,
                consistency,
                config.prompt_max_chars,
                subject=subject,
                **render_kwargs,
            ),
            encoding="utf-8",
        )
        created += 1

    return created, skipped, total


def generate_prompts(book_dir: Path, config: BookConfig, force: bool = False) -> tuple[int, int, int]:
    """Scaffold prompts/001.md .. NNN.md with a [SUBJECT] placeholder on each.

    Never overwrites a file that already exists unless force=True, so
    page-specific edits survive a rerun. Returns (created, skipped, total)."""
    return write_prompts(book_dir, config, page_subjects=None, force=force)


def regenerate_prompt_pages(
    book_dir: Path,
    config: BookConfig,
    page_subjects: dict[int, str],
    cover_subject: str | None = None,
) -> dict[str, object]:
    """Re-fill (overwrite) only the requested prompt pages from subjects.

    Mirrors `cmd_regenerate` for images, but for prompt subjects: the caller
    supplies a single JSON response covering the book and the page numbers to
    redo; those files are overwritten with fresh subjects merged against the
    deterministic boilerplate. Other pages are left untouched.

    Returns a dict with ``written`` (count of numbered pages rewritten) and
    ``cover`` (bool, whether cover.md was rewritten).
    """
    prompts_dir = book_dir / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)

    consistency = _resolved_consistency(config)
    total = config.page_count_max
    digits = max(3, len(str(total)))

    # Sanitize description (and title) for monochrome styles.
    description = _sanitize_monochrome(config.description, config.style, config.color_mode)
    title = _sanitize_monochrome(config.title, config.style, config.color_mode)
    render_kwargs = _prompt_render_kwargs(config)

    written = 0
    for page in sorted(page_subjects):
        subject = page_subjects[page]
        if not subject:
            continue
        path = prompts_dir / f"{page:0{digits}d}.md"
        path.write_text(
            render_prompt(
                title,
                description,
                config.style,
                consistency,
                config.prompt_max_chars,
                subject=subject,
                **render_kwargs,
            ),
            encoding="utf-8",
        )
        written += 1

    cover_written = False
    if cover_subject is not None and config.cover_filename:
        path = prompts_dir / "cover.md"
        # The cover prompt does not use the fill/closed-outline knobs, so pass
        # only the fields it actually accepts.
        cover_kwargs = {
            k: v for k, v in render_kwargs.items()
            if k in ("anatomy_guardrails", "quality_boost", "negative_prompt")
        }
        cover_kwargs["cover_title_text"] = bool(config.cover_title_text)
        cover_kwargs["cover_title_style"] = str(config.cover_title_style)
        path.write_text(
            render_cover_prompt(
                config.title,
                config.description,
                config.cover_style,
                consistency,
                config.prompt_max_chars,
                subject=cover_subject,
                **cover_kwargs,
            ),
            encoding="utf-8",
        )
        cover_written = True

    return {"written": written, "cover": cover_written}


def load_page_subjects(book_dir: Path) -> dict[int, str]:
    """Return {page_number: subject_text} for prompts/NNN.md files that
    already contain a filled subject (first line is not the [SUBJECT]
    placeholder). Missing or placeholder-only files are omitted, so the
    caller can tell which pages are done and which are still pending."""
    prompts_dir = book_dir / "prompts"
    if not prompts_dir.exists():
        return {}
    subjects: dict[int, str] = {}
    for path in sorted(prompts_dir.glob("[0-9]*.md")):
        match = _NUMBERED_PROMPT.match(path.name)
        if not match:
            continue
        page = int(match.group(1))
        text = path.read_text(encoding="utf-8").strip()
        first_line = text.split("\n", 1)[0] if text else ""
        if first_line and "[SUBJECT" not in first_line:
            subjects[page] = first_line
    return subjects


def generate_cover_prompt(book_dir: Path, config: BookConfig, force: bool = False, cover_subject: str | None = None) -> str | None:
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
    anatomy_guardrails = bool(config.prompt_anatomy_guardrails)
    quality_boost = bool(config.prompt_quality_boost)
    negative_prompt = str(config.prompt_negative)
    cover_title_text = bool(config.cover_title_text)
    cover_title_style = str(config.cover_title_style)

    path.write_text(
        render_cover_prompt(
            config.title,
            config.description,
            config.cover_style,
            consistency,
            config.prompt_max_chars,
            anatomy_guardrails=anatomy_guardrails,
            quality_boost=quality_boost,
            negative_prompt=negative_prompt,
            cover_title_text=cover_title_text,
            cover_title_style=cover_title_style,
            subject=cover_subject,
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
    theme = (config.description or config.title).strip()
    anatomy_guardrails = bool(config.prompt_anatomy_guardrails)
    quality_boost = bool(config.prompt_quality_boost)
    negative_prompt = str(config.prompt_negative)

    # Order matters: most important constraints first, least essential last.
    parts: list[tuple[str, str]] = [
        ("Theme", theme),
        ("Style", config.cover_style),
        ("Technical", "polished full-color children's book cover illustration, full-bleed to the edges, inviting, sellable at thumbnail size."),
    ]

    if anatomy_guardrails:
        parts.append(("Anatomy", _anatomy_section()))
    parts.append(("Layout", "keep the artwork full-bleed to the edges; no words, letters or numbers anywhere"))
    parts.append(("Negative", _negative_section()))

    if negative_prompt:
        parts.append(("Negative prompt", negative_prompt))

    # Least essential — trimmed first if over budget.
    for label, key in (
        ("Character style", "character_style"),
        ("Complexity", "complexity"),
        ("Target audience", "target_age"),
        ("Aspect ratio", "aspect_ratio"),
    ):
        value = consistency.get(key, "")
        if value:
            parts.append((label, value))

    body = _labeled(parts)
    return path.write_text(body + "\n", encoding="utf-8")
