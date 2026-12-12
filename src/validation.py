"""Book-level checks that aren't about a single image: page count bounds,
duplicate content, blank pages, and overall PASS/WARNING/FAIL status."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import BookConfig
from .pdf import PdfValidationResult


@dataclass
class Issue:
    level: str  # "ERROR" | "WARNING"
    code: str
    message: str


def check_page_count(count: int, config: BookConfig) -> list[Issue]:
    issues = []
    if count < config.page_count_min:
        issues.append(
            Issue(
                "ERROR",
                "page_count_too_low",
                f"{count} pages found, below configured minimum of {config.page_count_min}",
            )
        )
    if count > config.page_count_max:
        issues.append(
            Issue(
                "ERROR",
                "page_count_too_high",
                f"{count} pages found, above configured maximum of {config.page_count_max}",
            )
        )
    return issues


def detect_duplicates(content_hashes: list[tuple[str, str]]) -> list[Issue]:
    """content_hashes: list of (filename, content_hash). Reports WARNING per
    duplicate group; never removes anything."""
    by_hash: dict[str, list[str]] = {}
    for name, h in content_hashes:
        by_hash.setdefault(h, []).append(name)

    issues = []
    for h, names in by_hash.items():
        if len(names) > 1:
            issues.append(
                Issue(
                    "WARNING",
                    "duplicate_image",
                    f"Identical images: {', '.join(names)}",
                )
            )
    return issues


def check_prompt_coverage(prompts_dir: Path, pages_processed: int) -> list[Issue]:
    """If a prompts/ folder exists (from `kdp.py prompts`), flag when the
    number of planned page prompts doesn't match the number of interior
    images actually found — usually means some planned pages were never
    generated, or extra images got added without matching prompts."""
    if not prompts_dir.exists():
        return []
    prompt_count = len(
        [p for p in prompts_dir.glob("*.md") if p.stem not in ("cover", "cover_back")]
    )
    if prompt_count == 0 or prompt_count == pages_processed:
        return []
    return [
        Issue(
            "WARNING",
            "prompt_count_mismatch",
            f"{prompt_count} prompt files in {prompts_dir.name}/ but {pages_processed} "
            f"interior images found — check for planned pages that were never generated "
            f"(or generated images with no matching prompt).",
        )
    ]


def check_blank_page(filename: str, nonwhite_fraction: float, config: BookConfig) -> list[Issue]:
    if nonwhite_fraction >= config.blank_page_min_nonwhite_fraction:
        return []
    level = "ERROR" if config.blank_page_action == "fail" else "WARNING"
    return [
        Issue(
            level,
            "blank_page",
            f"{filename} is blank or nearly blank "
            f"({nonwhite_fraction * 100:.4f}% non-white pixels)",
        )
    ]


def check_solid_fill(
    filename: str, solid_black_fraction: float, config: BookConfig
) -> list[Issue]:
    """Flag a page whose largest solid black blob is too big to be line art.

    Coloring pages must stay colorable: big filled black shapes are a sign the
    generator ignored the "no solid black fills" instruction. Thin outlines
    (even large ones) don't trip this — see processing.solid_black_fraction.
    """
    threshold = float(config.solid_fill_max_fraction)
    if threshold <= 0 or solid_black_fraction <= threshold:
        return []
    level = "ERROR" if config.solid_fill_action == "fail" else "WARNING"
    return [
        Issue(
            level,
            "solid_black_fill",
            f"{filename} has a solid black area covering ~{solid_black_fraction * 100:.1f}% "
            f"of the page (max {threshold * 100:.0f}%) — regenerate it: coloring "
            f"pages should be outlines only, not filled black.",
        )
    ]


def check_source_resolution(
    filename: str, width: int, height: int, config: BookConfig
) -> list[Issue]:
    """Flag source images too small for the printable area.

    Effective DPI is measured against trim size minus the full content margin
    (safe margin + extra build margin) — the area an interior page actually
    fills after processing. A 1K Recraft page at 8.5x11 in is only ~112 DPI
    with 0.25 in margins (~113 DPI with the default 0.30 in content margin),
    so it looks soft in print even though the PDF is technically "300 DPI"
    canvas metadata.
    """
    min_dpi = float(config.source_min_dpi)
    if min_dpi <= 0 or not width or not height:
        return []
    usable_w = max(0.001, config.width_in - 2 * config.content_margin_in)
    usable_h = max(0.001, config.height_in - 2 * config.content_margin_in)
    effective_dpi = min(width / usable_w, height / usable_h)
    if effective_dpi >= min_dpi:
        return []
    level = "ERROR" if config.source_resolution_action == "fail" else "WARNING"
    return [
        Issue(
            level,
            "low_resolution",
            f"{filename} is {width}x{height} px (~{effective_dpi:.0f} DPI on the "
            f"printable area; configured minimum {min_dpi:.0f} DPI) — regenerate "
            f"it at higher resolution before publishing.",
        )
    ]


def check_pdf(result: PdfValidationResult) -> list[Issue]:
    issues = []
    if not result.exists:
        issues.append(Issue("ERROR", "pdf_missing", "Output PDF does not exist"))
        return issues
    if not result.opens:
        issues.append(Issue("ERROR", "pdf_unreadable", result.error or "PDF failed to open"))
        return issues
    if not result.page_count_matches:
        issues.append(
            Issue(
                "ERROR",
                "pdf_page_count_mismatch",
                f"PDF has {result.page_count} pages, expected {result.expected_page_count}",
            )
        )
    for p in result.pages:
        if not p.matches_expected:
            issues.append(
                Issue(
                    "ERROR",
                    "pdf_page_size_mismatch",
                    f"Page {p.page_number} is {p.width_in:.3f}x{p.height_in:.3f}in, "
                    f"expected the configured trim size",
                )
            )
    return issues


def overall_status(issues: list[Issue]) -> str:
    if any(i.level == "ERROR" for i in issues):
        return "FAILED"
    if any(i.level == "WARNING" for i in issues):
        return "WARNING"
    return "PASS"
