"""Deterministic KDP listing metadata scaffolding.

Reads book.yaml's `kdp` section and writes metadata.md: a field-by-field
crib sheet matching Amazon KDP's "Paperback Details" setup page, ready to
copy into the real KDP web form. No AI calls, no submission to Amazon —
this only produces a reference document.
"""
from __future__ import annotations

from pathlib import Path

from .config import BookConfig

PLACEHOLDER = "_not set — see skills/generate-kdp-metadata.md_"


def _text(value, placeholder=PLACEHOLDER) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return placeholder


def _full_name(person: dict) -> str:
    parts = [person.get("first_name", ""), person.get("last_name", "")]
    return " ".join(p for p in parts if p).strip()


def render_metadata(config: BookConfig) -> str:
    kdp = config.kdp
    author = kdp.get("author") or {}
    series = kdp.get("series") or {}
    reading_age = kdp.get("reading_age") or {}
    contributors = kdp.get("contributors") or []
    categories = kdp.get("categories") or []
    keywords = kdp.get("keywords") or []

    lines = [
        f"# KDP Listing Metadata — {config.title}",
        "",
        "Field-by-field values for Amazon KDP's Paperback Details setup page. "
        "Copy each section into the matching field on kdp.amazon.com.",
        "",
        "## Language",
        _text(kdp.get("language"), "english"),
        "",
        "## Book Title",
        _text(config.title),
        "",
        "## Subtitle (optional)",
        _text(kdp.get("subtitle"), "_(none)_"),
        "",
        "## Series (optional)",
    ]

    series_title = _text(series.get("title"), "")
    if series_title:
        lines.append(f"Title: {series_title}")
        lines.append(f"Book number: {_text(series.get('number'), '_(none)_')}")
    else:
        lines.append("_(not part of a series)_")
    lines.append("")

    lines += [
        "## Edition Number (optional)",
        _text(kdp.get("edition_number"), "_(none — first edition)_"),
        "",
        "## Author",
        _text(_full_name(author), "_not set — book.yaml kdp.author.first_name / last_name_"),
        "",
        "## Contributors (optional)",
    ]

    if contributors:
        for c in contributors:
            role = str(c.get("role", "contributor")).replace("_", " ").title()
            lines.append(f"- {role}: {_full_name(c)}")
    else:
        lines.append("_(none)_")
    lines.append("")

    lines += [
        "## Description",
        _text(kdp.get("description")),
        "",
        "## Publishing Rights",
        "Public domain work" if kdp.get("is_public_domain") else
        "I own the copyright and hold necessary publishing rights",
        "",
        "## Primary Audience",
        f"- Sexually explicit images or title: {'Yes' if kdp.get('is_adult_content') else 'No'}",
    ]

    if not kdp.get("is_adult_content"):
        age_min = _text(reading_age.get("min"), "_(none)_")
        age_max = _text(reading_age.get("max"), "_(none)_")
        lines.append(f"- Reading age: {age_min} to {age_max}")
    lines.append("")

    lines += [
        "## Primary Marketplace",
        _text(kdp.get("primary_marketplace"), "us"),
        "",
        "## Categories (up to 3)",
    ]
    if categories:
        lines += [f"- {c}" for c in categories]
    else:
        lines.append(PLACEHOLDER)
    lines.append("")

    lines.append("## Keywords (up to 7, 50 characters each)")
    if keywords:
        lines += [f"- {k}" for k in keywords]
    else:
        lines.append(PLACEHOLDER)
    lines.append("")

    lines += [
        "## Content Type",
        f"- Low-content book: {'Yes' if kdp.get('low_content_book') else 'No'}",
        f"- Large-print book: {'Yes' if kdp.get('large_print') else 'No'}",
    ]

    return "\n".join(lines) + "\n"


def generate_metadata(book_dir: Path, config: BookConfig, force: bool = False) -> str:
    """Writes metadata.md. Never overwrites an existing file unless
    force=True, so curated content survives a rerun. Returns "created" or
    "skipped"."""
    path = book_dir / "metadata.md"
    if path.exists() and not force:
        return "skipped"
    path.write_text(render_metadata(config), encoding="utf-8")
    return "created"
