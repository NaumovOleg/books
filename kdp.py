#!/usr/bin/env python3
"""KDP coloring book pipeline. One command builds a print-ready interior PDF
from a folder of finished page images. No AI calls, no manual per-page steps.

    python kdp.py build books/my-book
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

from src import config as cfgmod
from src import images as imgmod
from src import manifest as manifestmod
from src import pdf as pdfmod
from src import processing as procmod
from src import reporting
from src import validation as valmod


def _ensure_book_dirs(book_dir: Path) -> None:
    for name in ("input", "work", "output", "qa"):
        (book_dir / name).mkdir(parents=True, exist_ok=True)
    cfgmod.write_default_config(book_dir, title=book_dir.name.replace("-", " ").title())


def _page_digits(n: int) -> int:
    return max(3, len(str(n)))


def cmd_build(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    input_dir = book_dir / "input"
    work_dir = book_dir / "work"
    output_dir = book_dir / "output"
    qa_dir = book_dir / "qa"

    # Idempotent rebuild: wipe generated dirs, never touch input/.
    for d in (work_dir, output_dir, qa_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    pages_work_dir = work_dir / "pages"
    pages_work_dir.mkdir(parents=True, exist_ok=True)

    source_paths = imgmod.discover_images(input_dir)
    pages_found = len(source_paths)

    if pages_found == 0:
        print("BUILD FAILED\n")
        print(f"No supported images found in {input_dir}")
        print(f"Supported formats: {', '.join(sorted(imgmod.SUPPORTED_EXTENSIONS))}")
        return 1

    digits = _page_digits(pages_found)
    manifest_entries: list[manifestmod.PageEntry] = []
    content_hashes: list[tuple[str, str]] = []
    page_work_paths: list[Path] = []
    issues: list[valmod.Issue] = []

    for i, src_path in enumerate(source_paths, start=1):
        try:
            loaded = imgmod.safe_open(src_path)
        except imgmod.ImageDecodeError as e:
            print("BUILD FAILED\n")
            print(f"Invalid image:\n{e.path.name}\n")
            print(f"Reason:\n{e.reason}")
            return 1

        result = procmod.process_image(loaded.image, config)
        loaded.image.close()

        page_num = i
        out_name = f"{page_num:0{digits}d}.png"
        out_path = pages_work_dir / out_name
        result.image.save(out_path, format="PNG", dpi=(config.dpi, config.dpi))
        page_work_paths.append(out_path)

        blank_issues = valmod.check_blank_page(
            src_path.name, result.nonwhite_fraction, config
        )
        issues += blank_issues
        warnings = list(result.warnings) + [bi.message for bi in blank_issues]

        manifest_entries.append(
            manifestmod.PageEntry(
                source=src_path.name,
                page=page_num,
                status="OK",
                source_dimensions=(loaded.width, loaded.height),
                output_dimensions=config.canvas_size,
                file_hash=loaded.file_hash,
                content_hash=loaded.content_hash,
                warnings=warnings,
            )
        )
        content_hashes.append((src_path.name, loaded.content_hash))

    pages_processed = len(manifest_entries)
    pages_failed = 0

    issues += valmod.check_page_count(pages_processed, config)
    issues += valmod.detect_duplicates(content_hashes)

    pdf_path = output_dir / "interior.pdf"
    pdf_pages = 0
    expected_pdf_pages = pages_processed if config.output_pdf else 0

    if config.output_pdf:
        pdfmod.build_pdf(page_work_paths, pdf_path, config.dpi)
        pdf_result = pdfmod.validate_pdf(
            pdf_path, pages_processed, config.width_in, config.height_in
        )
        issues += valmod.check_pdf(pdf_result)
        pdf_pages = pdf_result.page_count

    if config.output_zip and pdf_path.exists():
        zip_path = output_dir / "interior.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(pdf_path, arcname="interior.pdf")

    status = valmod.overall_status(issues)

    manifestmod.write_manifest(output_dir / "manifest.json", manifest_entries)

    thumbs = [(e.source, page_work_paths[e.page - 1]) for e in manifest_entries]
    reporting.write_report_json(
        qa_dir / "report.json",
        status=status,
        pages_found=pages_found,
        pages_processed=pages_processed,
        pages_failed=pages_failed,
        issues=issues,
        pdf_pages=pdf_pages,
        expected_pdf_pages=expected_pdf_pages,
        trim_label=config.trim_label,
        dpi=config.dpi,
    )
    reporting.write_report_html(
        qa_dir / "report.html",
        title=config.title,
        status=status,
        pages_found=pages_found,
        pages_processed=pages_processed,
        pages_failed=pages_failed,
        issues=issues,
        pdf_pages=pdf_pages,
        expected_pdf_pages=expected_pdf_pages,
        trim_label=config.trim_label,
        dpi=config.dpi,
        page_thumbnails=thumbs,
    )

    banner = "BOOK BUILD COMPLETE" if status != "FAILED" else "BUILD FAILED"
    print(f"{banner}\n")
    print(f"Pages found: {pages_found}")
    print(f"Pages processed: {pages_processed}")
    print(f"Pages failed: {pages_failed}")
    print(f"Canvas: {config.width_in:g} x {config.height_in:g} in")
    print(f"Resolution: {config.dpi} DPI")
    if config.output_pdf:
        print(f"Output PDF: {pdf_path}")
    print(f"QA: {status}")
    if status != "PASS":
        for i in issues:
            print(f"  [{i.level}] {i.code}: {i.message}")

    return 0 if status != "FAILED" else 1


def cmd_validate(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
    config = cfgmod.load_config(book_dir)
    input_dir = book_dir / "input"
    output_dir = book_dir / "output"

    source_paths = imgmod.discover_images(input_dir)
    issues: list[valmod.Issue] = []
    content_hashes = []

    for src_path in source_paths:
        try:
            loaded = imgmod.safe_open(src_path)
        except imgmod.ImageDecodeError as e:
            issues.append(valmod.Issue("ERROR", "invalid_image", f"{e.path.name}: {e.reason}"))
            continue
        content_hashes.append((src_path.name, loaded.content_hash))
        fraction = procmod.nonwhite_fraction(loaded.image.convert("RGB"))
        issues += valmod.check_blank_page(src_path.name, fraction, config)
        loaded.image.close()

    issues += valmod.check_page_count(len(source_paths), config)
    issues += valmod.detect_duplicates(content_hashes)

    pdf_path = output_dir / "interior.pdf"
    if pdf_path.exists():
        result = pdfmod.validate_pdf(pdf_path, len(source_paths), config.width_in, config.height_in)
        issues += valmod.check_pdf(result)
    else:
        issues.append(valmod.Issue("WARNING", "pdf_missing", "No output/interior.pdf yet — run build"))

    status = valmod.overall_status(issues)
    print(f"VALIDATION: {status}\n")
    print(f"Source images: {len(source_paths)}")
    for i in issues:
        print(f"  [{i.level}] {i.code}: {i.message}")
    if not issues:
        print("  No issues found.")
    return 0 if status != "FAILED" else 1


def cmd_status(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
    config = cfgmod.load_config(book_dir)
    input_dir = book_dir / "input"
    output_dir = book_dir / "output"
    qa_dir = book_dir / "qa"

    n_inputs = len(imgmod.discover_images(input_dir))
    print(f"Book: {config.title}")
    print(f"Path: {book_dir}")
    print(f"Trim size: {config.trim_label} in @ {config.dpi} DPI "
          f"({config.width_px}x{config.height_px} px)")
    print(f"Color mode: {config.color_mode}")
    print(f"Input images: {n_inputs}")

    pdf_path = output_dir / "interior.pdf"
    print(f"Output PDF: {'present' if pdf_path.exists() else 'not built'}")

    report_path = qa_dir / "report.json"
    if report_path.exists():
        report = json.loads(report_path.read_text())
        print(f"Last QA status: {report['status']}")
        print(f"Last pages processed: {report['pages_processed']}")
    else:
        print("Last QA status: none (never built)")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
    for name in ("work", "output", "qa"):
        d = book_dir / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    print(f"Cleaned work/, output/, qa/ in {book_dir}")
    print("input/ left untouched.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="kdp.py", description="KDP coloring book pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Run the full pipeline for a book")
    p_build.add_argument("book_dir", help="Path to the book folder, e.g. books/my-book")
    p_build.set_defaults(func=cmd_build)

    p_validate = sub.add_parser("validate", help="Validate inputs and existing output without rebuilding")
    p_validate.add_argument("book_dir")
    p_validate.set_defaults(func=cmd_validate)

    p_status = sub.add_parser("status", help="Show book configuration and last build status")
    p_status.add_argument("book_dir")
    p_status.set_defaults(func=cmd_status)

    p_clean = sub.add_parser("clean", help="Remove generated work/output/qa (never touches input/)")
    p_clean.add_argument("book_dir")
    p_clean.set_defaults(func=cmd_clean)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
