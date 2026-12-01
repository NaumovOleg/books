"""Build the interior PDF from processed page images, and validate the
resulting PDF file itself (not just the source images)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz
from PIL import Image

POINTS_PER_INCH = 72.0


def build_pdf(page_paths: list[Path], out_path: Path, dpi: int) -> None:
    if not page_paths:
        raise ValueError("No pages to build a PDF from")

    # ponytail: keeps every page's pixels in memory for the duration of the
    # save() call (Pillow's save_all API wants a concrete list). Fine up to
    # a few hundred pages at 300 DPI; switch to per-page PDF merge with
    # PyMuPDF if a book ever needs to scale past that.
    images = [Image.open(p) for p in page_paths]
    first, rest = images[0], images[1:]
    first.save(
        out_path,
        format="PDF",
        save_all=True,
        append_images=rest,
        resolution=float(dpi),
    )
    for im in images:
        im.close()

    _strip_timestamps(out_path)


def build_cover_pdf(
    image_path: Path, out_path: Path, width_in: float, height_in: float
) -> None:
    """One-page PDF with an *exact* physical size, independent of pixel
    rounding. Used for the full-bleed cover: 8.75 x 11.25 in = 630 x 810 pt."""
    doc = fitz.open()
    page = doc.new_page(
        width=width_in * POINTS_PER_INCH, height=height_in * POINTS_PER_INCH
    )
    page.insert_image(page.rect, filename=str(image_path), keep_proportion=False)
    doc.save(out_path)
    doc.close()
    _strip_timestamps(out_path)


def _strip_timestamps(pdf_path: Path) -> None:
    """Pillow embeds the current wall-clock time as CreationDate/ModDate,
    which makes an otherwise-identical rebuild produce a byte-different PDF.
    Pin both to a fixed epoch so builds are reproducible."""
    fixed = "D:20000101000000Z"
    doc = fitz.open(pdf_path)
    doc.set_metadata({**doc.metadata, "creationDate": fixed, "modDate": fixed})
    # MuPDF puts a fresh random /ID in the trailer even with no_new_id=1.
    # Pin it so a cover PDF built from identical pixels is byte-identical too.
    doc.xref_set_key(
        -1, "ID", "[<00000000000000000000000000000000><00000000000000000000000000000000>]"
    )
    tmp_path = pdf_path.with_suffix(".tmp.pdf")
    doc.save(tmp_path, garbage=4, deflate=True, no_new_id=True, reproducible=True)
    doc.close()
    tmp_path.replace(pdf_path)


@dataclass
class PdfPageCheck:
    page_number: int
    width_pt: float
    height_pt: float
    width_in: float
    height_in: float
    matches_expected: bool


@dataclass
class PdfValidationResult:
    exists: bool
    opens: bool
    page_count: int
    expected_page_count: int
    page_count_matches: bool
    pages: list[PdfPageCheck]
    all_pages_match_size: bool
    error: str | None = None


def validate_pdf(
    pdf_path: Path,
    expected_page_count: int,
    expected_width_in: float,
    expected_height_in: float,
    tolerance_pt: float = 1.0,
) -> PdfValidationResult:
    if not pdf_path.exists():
        return PdfValidationResult(
            exists=False,
            opens=False,
            page_count=0,
            expected_page_count=expected_page_count,
            page_count_matches=False,
            pages=[],
            all_pages_match_size=False,
            error="PDF file does not exist",
        )

    try:
        doc = fitz.open(pdf_path)
    except Exception as e:  # noqa: BLE001 - report any open failure as validation error
        return PdfValidationResult(
            exists=True,
            opens=False,
            page_count=0,
            expected_page_count=expected_page_count,
            page_count_matches=False,
            pages=[],
            all_pages_match_size=False,
            error=f"Failed to open PDF: {e}",
        )

    expected_w_pt = expected_width_in * POINTS_PER_INCH
    expected_h_pt = expected_height_in * POINTS_PER_INCH

    pages = []
    all_match = True
    for i, page in enumerate(doc):
        rect = page.rect
        matches = (
            abs(rect.width - expected_w_pt) <= tolerance_pt
            and abs(rect.height - expected_h_pt) <= tolerance_pt
        )
        all_match = all_match and matches
        pages.append(
            PdfPageCheck(
                page_number=i + 1,
                width_pt=rect.width,
                height_pt=rect.height,
                width_in=rect.width / POINTS_PER_INCH,
                height_in=rect.height / POINTS_PER_INCH,
                matches_expected=matches,
            )
        )

    page_count = doc.page_count
    doc.close()

    return PdfValidationResult(
        exists=True,
        opens=True,
        page_count=page_count,
        expected_page_count=expected_page_count,
        page_count_matches=page_count == expected_page_count,
        pages=pages,
        all_pages_match_size=all_match,
    )
