#!/usr/bin/env python3
"""KDP coloring book pipeline. One command builds a print-ready interior PDF
from a folder of finished page images. The build path makes no AI calls; the
optional `generate` / `regenerate` commands create images with the provider
selected in book.yaml (Recraft or Adobe Firefly).

    python kdp.py build books/my-book
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageStat

from src import config as cfgmod
from src import cover as covermod
from src import envfile as envfilemod
from src import images as imgmod
from src import manifest as manifestmod
from src import metadata as metadatamod
from src import pdf as pdfmod
from src import processing as procmod
from src import prompts as promptsmod
from src import recraft as recraftmod
from src import reporting
from src import style as stylemod
from src import validation as valmod


def _resolve_book_dir(book_dir: Path) -> Path:
    """Resolve a bare book name to books/<name> so books always live there.

    ``my-book`` -> ``books/my-book`` (whether or not it exists yet).
    An explicit path (``books/my-book``, ``/abs/path``, ``./other``) is
    honored as given, so books outside books/ still work when named directly.
    """
    if not book_dir.is_absolute() and len(book_dir.parts) == 1:
        return Path("books") / book_dir
    return book_dir


def _ensure_book_dirs(book_dir: Path) -> None:
    for name in ("input", "work", "output", "qa"):
        (book_dir / name).mkdir(parents=True, exist_ok=True)
    cfgmod.write_default_config(book_dir, title=book_dir.name.replace("-", " ").title())


def _page_digits(n: int) -> int:
    return max(3, len(str(n)))


def _page_count_ambiguous_note(config: cfgmod.BookConfig) -> None:
    if config.page_count_min != config.page_count_max:
        print(
            f"Note: page_count.min ({config.page_count_min}) != max "
            f"({config.page_count_max}) — using max as the target page count. "
            f"Set both to the same number once you know exactly how many pages "
            f"this book will have."
        )


def _last_qa_status(book_dir: Path) -> str | None:
    report_path = book_dir / "qa" / "report.json"
    if not report_path.exists():
        return None
    return json.loads(report_path.read_text()).get("status")


def cmd_build(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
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

    cover_path = None
    cover_back_path = None
    excluded_covers: set[Path] = set()
    for name, target in (
        (config.cover_filename, "cover"),
        (config.cover_back_filename, "cover_back"),
    ):
        if not name:
            continue
        matches = [p for p in source_paths if p.name == name]
        if not matches:
            print("BUILD FAILED\n")
            print(f"Configured {target} image not found in {input_dir}:\n{name}")
            return 1
        excluded_covers.add(matches[0])
        if target == "cover":
            cover_path = matches[0]
        else:
            cover_back_path = matches[0]
    source_paths = [p for p in source_paths if p not in excluded_covers]

    pages_found = len(source_paths)

    if pages_found == 0:
        print("BUILD FAILED\n")
        print(f"No supported interior images found in {input_dir}")
        print(f"Supported formats: {', '.join(sorted(imgmod.SUPPORTED_EXTENSIONS))}")
        return 1

    issues: list[valmod.Issue] = []
    cover_info = None
    if cover_path is not None:
        try:
            loaded_cover = imgmod.safe_open(cover_path)
        except imgmod.ImageDecodeError as e:
            print("BUILD FAILED\n")
            print(f"Invalid cover image:\n{e.path.name}\n")
            print(f"Reason:\n{e.reason}")
            return 1
        # Covers ignore the extra interior inset, so measure their resolution
        # against the same margin the cover-processing step actually uses.
        issues += valmod.check_source_resolution(
            f"COVER: {cover_path.name}",
            loaded_cover.width,
            loaded_cover.height,
            replace(config, extra_safe_margin_in=0.0),
        )
        # Covers are full-bleed: the extra interior-edge inset must not apply.
        # Use safe_margin_in=0 so the cover art bleeds to the edge of the
        # trim-size canvas. Directly resize to exact canvas dimensions so the
        # cover art fills the entire page without any interior-safe-margin fields.
        cover_w_px = config.width_px
        cover_h_px = config.height_px
        cover_resized = loaded_cover.image.resize(
            (cover_w_px, cover_h_px), Image.LANCZOS
        )
        # Add minimal white border only if image is smaller than canvas (shouldn't happen
        # with normal cover art, but safety net).
        if cover_resized.size[0] < cover_w_px or cover_resized.size[1] < cover_h_px:
            cover_canvas = Image.new("RGB", (cover_w_px, cover_h_px), (255, 255, 255))
            offset = ((cover_w_px - cover_resized.size[0]) // 2,
                      (cover_h_px - cover_resized.size[1]) // 2)
            cover_canvas.paste(cover_resized, offset)
            cover_resized = cover_canvas
        cover_processed = type('obj', (object,), {'image': cover_resized})()
        loaded_cover.image.close()
        cover_image = covermod.add_cover_text(cover_processed.image, config)
        cover_out_path = output_dir / "cover.png"
        cover_image.save(cover_out_path, format="PNG", dpi=(config.dpi, config.dpi))
        cover_info = {
            "source": cover_path.name,
            "source_dimensions": [loaded_cover.width, loaded_cover.height],
            "output_dimensions": list(config.canvas_size),
            "output_path": "cover.png",
            "file_hash": loaded_cover.file_hash,
        }

    cover_pdf_path = output_dir / "cover.pdf"
    cover_front_pdf_path = output_dir / "cover_front.pdf"
    if config.output_pdf and cover_info is not None:
        # KDP wants one wraparound cover PDF: back + spine + front, with bleed
        # on the outside edges only. Each panel is trim size plus bleed on its
        # OUTER edge only (the inner edge abuts the spine directly), so the
        # wrap width is 2*trim + spine + 2*bleed — matching the PDF page size
        # exactly with no horizontal squishing. Build that from the titled
        # cover; the back is plain white unless cover_back names an image in
        # input/.
        bleed_px = round(float(config.cover_bleed_in) * config.dpi)
        panel_w = config.width_px + bleed_px        # trim width + one outer bleed edge
        panel_h = config.height_px + 2 * bleed_px   # trim height + top + bottom bleed

        def _fit_panel(source: Image.Image) -> Image.Image:
            scale = max(panel_w / source.width, panel_h / source.height)
            resized_w = max(1, round(source.width * scale))
            resized_h = max(1, round(source.height * scale))
            scaled = source.resize((resized_w, resized_h), Image.LANCZOS)
            left = (resized_w - panel_w) // 2
            top = (resized_h - panel_h) // 2
            return scaled.crop((left, top, left + panel_w, top + panel_h))

        with Image.open(cover_out_path) as fh:
            titled = fh.convert("RGB")
        front_panel = _fit_panel(titled)
        front_bleed_path = work_dir / "cover_bleed.png"
        front_panel.save(front_bleed_path, format="PNG", dpi=(config.dpi, config.dpi))

        # Reference only: the front cover on its own, still full-bleed.
        front_w_in = config.width_in + 2 * config.cover_bleed_in
        front_h_in = config.height_in + 2 * config.cover_bleed_in
        pdfmod.build_cover_pdf(front_bleed_path, cover_front_pdf_path, front_w_in, front_h_in)

        if cover_back_path is not None:
            try:
                loaded_back = imgmod.safe_open(cover_back_path)
            except imgmod.ImageDecodeError as e:
                print("BUILD FAILED\n")
                print(f"Invalid back cover image:\n{e.path.name}\n")
                print(f"Reason:\n{e.reason}")
                return 1
            back_trim = loaded_back.image.convert("RGB").resize(
                (config.width_px, config.height_px), Image.LANCZOS
            )
            loaded_back.image.close()
            back_panel = _fit_panel(back_trim)
        else:
            # Use the front cover image for the back when no separate back cover is configured.
            back_panel = front_panel

        spine_in = float(config.spine_width_in)
        spine_px = round(spine_in * config.dpi)
        wrap_w = 2 * panel_w + spine_px       # = 2*trim + spine + 2*bleed
        wrap = Image.new("RGB", (wrap_w, panel_h), (255, 255, 255))
        wrap.paste(back_panel, (0, 0))
        wrap.paste(front_panel, (panel_w + spine_px, 0))
        # Give the narrow spine a calm colour sampled from the front edge.
        sample = front_panel.crop(
            (
                0,
                bleed_px,
                max(1, min(40, panel_w // 10)),
                panel_h - bleed_px,
            )
        )
        spine_rgb = tuple(int(v) for v in ImageStat.Stat(sample).mean)
        for x in range(panel_w, panel_w + spine_px):
            for y in range(panel_h):
                wrap.putpixel((x, y), spine_rgb)
        wrap_path = work_dir / "cover_wrap.png"
        wrap.save(wrap_path, format="PNG", dpi=(config.dpi, config.dpi))

        cover_w_in = 2 * config.width_in + spine_in + 2 * config.cover_bleed_in
        cover_h_in = config.height_in + 2 * config.cover_bleed_in
        pdfmod.build_cover_pdf(wrap_path, cover_pdf_path, cover_w_in, cover_h_in)
        cover_check = pdfmod.validate_pdf(cover_pdf_path, 1, cover_w_in, cover_h_in)
        if not (
            cover_check.exists
            and cover_check.opens
            and cover_check.page_count_matches
            and cover_check.all_pages_match_size
        ):
            issues.append(
                valmod.Issue(
                    "ERROR",
                    "cover_pdf_invalid",
                    f"Cover PDF failed validation: {cover_check.error or 'unexpected page size/count'}",
                )
            )
        cover_info["output_pdf"] = "cover.pdf"
        cover_info["output_front_pdf"] = "cover_front.pdf"
        cover_info["pdf_size_in"] = [round(cover_w_in, 3), round(cover_h_in, 3)]
        cover_info["spine_in"] = round(spine_in, 3)

    digits = _page_digits(pages_found)
    manifest_entries: list[manifestmod.PageEntry] = []
    content_hashes: list[tuple[str, str]] = []
    page_work_paths: list[Path] = []

    for i, src_path in enumerate(source_paths, start=1):
        try:
            loaded = imgmod.safe_open(src_path)
        except imgmod.ImageDecodeError as e:
            print("BUILD FAILED\n")
            print(f"Invalid image:\n{e.path.name}\n")
            print(f"Reason:\n{e.reason}")
            return 1

        issues += valmod.check_source_resolution(
            src_path.name, loaded.width, loaded.height, config
        )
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
        solid_issues = valmod.check_solid_fill(
            src_path.name, result.solid_black_fraction, config
        )
        issues += solid_issues
        warnings = list(result.warnings) + [
            bi.message for bi in blank_issues + solid_issues
        ]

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
    issues += valmod.check_prompt_coverage(book_dir / "prompts", pages_processed)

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

    zip_entries: list[tuple[Path, str]] = []
    if pdf_path.exists():
        zip_entries.append((pdf_path, "interior.pdf"))
    if cover_pdf_path.exists():
        zip_entries.append((cover_pdf_path, "cover.pdf"))
    if config.output_zip and zip_entries:
        zip_path = output_dir / "interior.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for path, arcname in zip_entries:
                zf.write(path, arcname=arcname)

    status = valmod.overall_status(issues)

    manifestmod.write_manifest(output_dir / "manifest.json", manifest_entries, cover=cover_info)

    thumbs = [(e.source, page_work_paths[e.page - 1]) for e in manifest_entries]
    if cover_info is not None:
        thumbs = [(f"COVER: {cover_info['source']}", cover_out_path)] + thumbs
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
    if cover_info is not None:
        print(f"Cover: {cover_info['source']} -> {cover_out_path} (excluded from interior)")
        if cover_pdf_path.exists() and cover_info.get("pdf_size_in"):
            w, h = cover_info["pdf_size_in"]
            print(f"Cover PDF: {cover_pdf_path} ({w:g} x {h:g} in, wrap)")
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
    book_dir = _resolve_book_dir(Path(args.book_dir))
    config = cfgmod.load_config(book_dir)
    input_dir = book_dir / "input"
    output_dir = book_dir / "output"

    all_source_paths = imgmod.discover_images(input_dir)
    excluded = {name for name in (config.cover_filename, config.cover_back_filename) if name}
    source_paths = [p for p in all_source_paths if p.name not in excluded]
    issues: list[valmod.Issue] = []
    content_hashes = []

    if config.cover_filename:
        cover_candidates = [
            p for p in all_source_paths if p.name == config.cover_filename
        ]
        if cover_candidates:
            try:
                loaded_cover = imgmod.safe_open(cover_candidates[0])
            except imgmod.ImageDecodeError as e:
                issues.append(
                    valmod.Issue("ERROR", "invalid_image", f"{e.path.name}: {e.reason}")
                )
            else:
                issues += valmod.check_source_resolution(
                    f"COVER: {cover_candidates[0].name}",
                    loaded_cover.width,
                    loaded_cover.height,
                    config,
                )
                loaded_cover.image.close()

    for src_path in source_paths:
        try:
            loaded = imgmod.safe_open(src_path)
        except imgmod.ImageDecodeError as e:
            issues.append(valmod.Issue("ERROR", "invalid_image", f"{e.path.name}: {e.reason}"))
            continue
        content_hashes.append((src_path.name, loaded.content_hash))
        issues += valmod.check_source_resolution(
            src_path.name, loaded.width, loaded.height, config
        )
        rgb = loaded.image.convert("RGB")
        fraction = procmod.nonwhite_fraction(rgb)
        issues += valmod.check_blank_page(src_path.name, fraction, config)
        solid = procmod.solid_black_fraction(rgb)
        issues += valmod.check_solid_fill(src_path.name, solid, config)
        loaded.image.close()

    issues += valmod.check_page_count(len(source_paths), config)
    issues += valmod.detect_duplicates(content_hashes)
    issues += valmod.check_prompt_coverage(book_dir / "prompts", len(source_paths))

    pdf_path = output_dir / "interior.pdf"
    if pdf_path.exists():
        result = pdfmod.validate_pdf(pdf_path, len(source_paths), config.width_in, config.height_in)
        issues += valmod.check_pdf(result)
    else:
        issues.append(valmod.Issue("WARNING", "pdf_missing", "No output/interior.pdf yet — run build"))

    if config.cover_filename:
        cover_pdf_path = output_dir / "cover.pdf"
        cover_w = 2 * config.width_in + config.spine_width_in + 2 * config.cover_bleed_in
        cover_h = config.height_in + 2 * config.cover_bleed_in
        if cover_pdf_path.exists():
            cover_result = pdfmod.validate_pdf(cover_pdf_path, 1, cover_w, cover_h)
            if not (
                cover_result.exists
                and cover_result.opens
                and cover_result.page_count_matches
                and cover_result.all_pages_match_size
            ):
                issues.append(
                    valmod.Issue(
                        "ERROR",
                        "cover_pdf_invalid",
                        f"output/cover.pdf failed validation "
                        f"({cover_result.error or 'unexpected page size/count'})",
                    )
                )
        else:
            issues.append(
                valmod.Issue(
                    "WARNING",
                    "cover_pdf_missing",
                    "No output/cover.pdf yet — run build",
                )
            )

    status = valmod.overall_status(issues)
    print(f"VALIDATION: {status}\n")
    print(f"Source images: {len(source_paths)}")
    if config.cover_filename:
        print(f"Cover PDF: {'present' if (output_dir / 'cover.pdf').exists() else 'not built'}")
    for i in issues:
        print(f"  [{i.level}] {i.code}: {i.message}")
    if not issues:
        print("  No issues found.")
    return 0 if status != "FAILED" else 1


def cmd_status(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
    config = cfgmod.load_config(book_dir)
    input_dir = book_dir / "input"
    output_dir = book_dir / "output"
    qa_dir = book_dir / "qa"

    all_inputs = imgmod.discover_images(input_dir)
    excluded = {name for name in (config.cover_filename, config.cover_back_filename) if name}
    n_interior = len([p for p in all_inputs if p.name not in excluded])
    print(f"Book: {config.title}")
    print(f"Path: {book_dir}")
    print(f"Trim size: {config.trim_label} in @ {config.dpi} DPI "
          f"({config.width_px}x{config.height_px} px)")
    print(f"Color mode: {config.color_mode}")
    print(f"Interior images: {n_interior}")
    print(f"Cover: {config.cover_filename or 'not set'}")
    print(f"Image provider: {config.generator_provider} (from book.yaml)")

    pdf_path = output_dir / "interior.pdf"
    print(f"Output PDF: {'present' if pdf_path.exists() else 'not built'}")
    if config.cover_filename:
        cover_pdf_path = output_dir / "cover.pdf"
        print(f"Cover PDF: {'present' if cover_pdf_path.exists() else 'not built'}")

    report_path = qa_dir / "report.json"
    if report_path.exists():
        report = json.loads(report_path.read_text())
        qa_status = report["status"]
        print(f"Last QA status: {qa_status}")
        print(f"Last pages processed: {report['pages_processed']}")
        if qa_status != "PASS":
            print("  ⚠ Not clean — likely placeholder/incomplete content. See qa/report.html.")
    else:
        qa_status = None
        print("Last QA status: none (never built)")

    if (book_dir / "metadata.md").exists() and qa_status != "PASS":
        print("  ⚠ metadata.md exists but last build wasn't clean — it may describe content that isn't final yet.")
    return 0


def cmd_prompts(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    if args.json_file:
        # A single JSON response covering the whole book: fill every page's
        # subject at once so the model has full book context and knows which
        # pages are done vs pending. Parsed and distributed to prompts/*.md.
        with open(args.json_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        if not isinstance(payload, dict) or "pages" not in payload:
            print(f"Error: {args.json_file} must be a JSON object with a 'pages' array")
            return 1
        page_subjects: dict[int, str] = {}
        for entry in payload.get("pages") or []:
            try:
                page = int(entry["page"])
            except (KeyError, TypeError, ValueError):
                print(f"Error: each page entry needs an integer 'page': {entry!r}")
                return 1
            subject = str(entry.get("subject") or "").strip()
            if subject:
                page_subjects[page] = subject
        cover = payload.get("cover") or {}
        cover_subject = str(cover.get("subject") or "").strip() or None

        created, skipped, total = promptsmod.write_prompts(
            book_dir, config, page_subjects=page_subjects, force=args.force
        )
        cover_result = promptsmod.generate_cover_prompt(
            book_dir, config, force=args.force, cover_subject=cover_subject
        )
        print(f"Prompts: {created} created, {skipped} skipped (already existed), {total} total")
        if cover_result is not None:
            print(f"Cover prompt: {cover_result} -> {book_dir / 'prompts' / 'cover.md'}")
        print(f"Location: {book_dir / 'prompts'}")
        _page_count_ambiguous_note(config)
        return 0

    created, skipped, total = promptsmod.generate_prompts(book_dir, config, force=args.force)
    cover_result = promptsmod.generate_cover_prompt(book_dir, config, force=args.force)
    cover_back_result = promptsmod.generate_cover_back_prompt(book_dir, config, force=args.force)

    print(f"Prompts: {created} created, {skipped} skipped (already existed), {total} total")
    if cover_result is not None:
        print(f"Cover prompt: {cover_result} -> {book_dir / 'prompts' / 'cover.md'}")
    if cover_back_result is not None:
        print(f"Cover back prompt: {cover_back_result} -> {book_dir / 'prompts' / 'cover_back.md'}")
    print(f"Location: {book_dir / 'prompts'}")
    if not config.description:
        print(
            "Note: book.yaml has no 'description' set — prompts fall back to the "
            "title only. Add a description for more specific prompts."
        )
    _page_count_ambiguous_note(config)
    return 0


def cmd_regenerate_prompts(args: argparse.Namespace) -> int:
    """Re-fill specific prompt pages from a single JSON response.

    Mirrors `regenerate` for images, but for prompt subjects: supply a
    single JSON response covering the book plus the page numbers/names to
    redo (e.g. `025 cover`). Those files are overwritten with fresh subjects
    merged against the deterministic boilerplate; all other pages are left
    untouched.

    JSON schema:
        {
          "pages": [{"page": 1, "subject": "..."}, ...],
          "cover": {"subject": "..."}   # optional, only when a cover is set
        }
    """
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    prompts_dir = book_dir / "prompts"
    names = _resolve_prompt_names(prompts_dir, args.pages)
    if names is None:
        return 1

    if not args.json_file:
        print("Error: --json-file is required for regenerate-prompts")
        return 1

    with open(args.json_file, "r", encoding="utf-8") as f:
        payload = json.load(f)
    if not isinstance(payload, dict) or "pages" not in payload:
        print(f"Error: {args.json_file} must be a JSON object with a 'pages' array")
        return 1

    page_subjects: dict[int, str] = {}
    for entry in payload.get("pages") or []:
        try:
            page = int(entry["page"])
        except (KeyError, TypeError, ValueError):
            print(f"Error: each page entry needs an integer 'page': {entry!r}")
            return 1
        subject = str(entry.get("subject") or "").strip()
        if subject:
            page_subjects[page] = subject

    cover_subject = None
    cover_entry = payload.get("cover") or {}
    if cover_entry:
        cover_subject = str(cover_entry.get("subject") or "").strip() or None

    # Keep only the pages the user actually asked to regenerate.
    requested_numbers: dict[int, str] = {}
    for name in names:
        if name.isdigit():
            requested_numbers[int(name)] = page_subjects.get(int(name), "")

    result = promptsmod.regenerate_prompt_pages(
        book_dir, config, requested_numbers, cover_subject=cover_subject
    )

    print(f"Regenerated {result['written']} prompt page(s) in {prompts_dir}")
    if result["cover"]:
        print(f"Cover prompt: rewritten -> {prompts_dir / 'cover.md'}")
    print(f"Location: {prompts_dir}")
    return 0


def cmd_metadata(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    result = metadatamod.generate_metadata(book_dir, config, force=args.force)

    print(f"Metadata: {result} -> {book_dir / 'metadata.md'}")
    if not config.kdp.get("author", {}).get("last_name"):
        print(
            "Note: book.yaml kdp.author is not set — fill it in before publishing; "
            "never guess an author name."
        )
    _page_count_ambiguous_note(config)

    qa_status = _last_qa_status(book_dir)
    if qa_status is None:
        print(
            "Note: no build yet (qa/report.json missing) — metadata should describe "
            "the final book, not placeholder content. Run `kdp.py build` first once "
            "real pages are in input/."
        )
    elif qa_status != "PASS":
        print(
            f"Note: last build status was {qa_status} — this metadata may be describing "
            f"placeholder/incomplete content. Re-run after a clean build."
        )
    return 0


def _resolve_prompt_names(prompts_dir: Path, requested: list[str]) -> list[str] | None:
    """Turn user-typed page names into actual prompt stems.

    ``25`` matches ``025.md``; ``cover`` matches ``cover.md``. Returns None
    (after printing an error) if any name is missing.
    """
    available = {p.stem: p for p in prompts_dir.glob("*.md")}
    resolved: list[str] = []
    for raw in requested:
        name = raw.strip().lower()
        if name.isdigit():
            matches = sorted(
                stem for stem in available if stem.isdigit() and int(stem) == int(name)
            )
            if not matches:
                print(f"No prompt found for page {raw} in {prompts_dir}")
                return None
            name = matches[0]
        if name not in available:
            print(f"No prompt file '{name}.md' in {prompts_dir}")
            return None
        resolved.append(name)
    return resolved


def _normalize_generated_png(path: Path, input_dir: Path, name: str) -> Path:
    """Ensure a regenerated image is exactly ``input/<name>.png``.

    Providers may return JPEG data despite our PNG request; convert it and
    remove any other same-stem file so build never sees two versions of a
    page.
    """
    target = input_dir / f"{name}.png"
    if path == target:
        return target
    with Image.open(path) as im:
        im.save(target, format="PNG")
    for stale in input_dir.glob(f"{name}.*"):
        if stale != target:
            stale.unlink()
    return target


def cmd_generate(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    if not any((book_dir / "prompts").glob("*.md")):
        print(
            f"No prompt files in {book_dir / 'prompts'} — run "
            f"`python kdp.py prompts {book_dir}` first."
        )
        return 1

    provider = config.generator_provider
    print(f"Provider: {provider} (from book.yaml: generate.provider)")
    no_solid_fills = bool(config.generate.get("no_solid_fills", True))
    skip_existing = getattr(args, "skip_existing", True)
    quiet = bool(getattr(args, "quiet", False)) or recraftmod.is_quiet()
    if provider == "recraft":
        settings = recraftmod.settings_from_config(config)
        done = recraftmod.generate_book(
            book_dir,
            delay=args.delay,
            start=args.start,
            limit=args.limit,
            include_cover=args.include_cover,
            dry_run=args.dry_run,
            width_in=config.width_in,
            height_in=config.height_in,
            aspect_ratio_hint=config.consistency.get("aspect_ratio", ""),
            monochrome=bool(config.generate.get("monochrome", False)),
            monochrome_threshold=int(config.line_art.get("threshold", 170)),
            no_solid_fills=no_solid_fills,
            skip_existing=skip_existing,
            quiet=quiet,
            **settings,
        )
    else:
        print(f"Unsupported provider: {provider}. Only 'recraft' is supported.")
        return 1

    # Also check for cover_back prompt and generate if it exists
    prompts_dir = book_dir / "prompts"
    cover_back_prompt = prompts_dir / "cover_back.md"
    if cover_back_prompt.exists() and cover_back_prompt not in [p for p in prompts_dir.glob("*.md")]:
        # The generate_book function may not have included it,
        # so generate it now
        import subprocess
        result = subprocess.run(
            ["python3", "kdp.py", "regenerate", str(book_dir), "cover_back"],
            capture_output=True, text=True,
            cwd="/Users/oleg/Documents/projects/kdp",
        )
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(result.stderr)

    if args.dry_run:
        print(f"\nDry run complete — no requests sent ({provider}).")
    else:
        print(f"\nGenerated {done} image(s) with {provider}.")
        print(f"Saved to: {book_dir / 'input'}")
    return 0


def cmd_regenerate(args: argparse.Namespace) -> int:
    """Re-generate specific page images (e.g. one drawn incorrectly)."""
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    prompts_dir = book_dir / "prompts"
    names = _resolve_prompt_names(prompts_dir, args.pages)
    if names is None:
        return 1

    provider = config.generator_provider
    dry_run = args.dry_run
    input_dir = book_dir / "input"
    no_solid_fills = bool(config.generate.get("no_solid_fills", True))
    quiet = bool(getattr(args, "quiet", False)) or recraftmod.is_quiet()
    print(f"Provider: {provider} (from book.yaml: generate.provider)")

    if provider == "recraft":
        settings = recraftmod.settings_from_config(config)
        headers = None if dry_run else recraftmod.auth_headers()
        monochrome = bool(config.generate.get("monochrome", False))
        monochrome_threshold = int(config.line_art.get("threshold", 170))

        resolved_model, resolved_style_id, reference_images = (
            recraftmod.resolve_style_settings(
                book_dir,
                model=settings["model"],
                style_id=settings["style_id"],
            )
        )

        # Collect requests in quiet mode so they can be written to request.json.
        requests_log: list[dict] = []

        def generate_one(name: str, prompt: str) -> Path | None:
            return recraftmod.generate_one(
                name,
                prompt,
                input_dir,
                headers=headers,
                dry_run=dry_run,
                monochrome=monochrome,
                monochrome_threshold=monochrome_threshold,
                no_solid_fills=no_solid_fills,
                model=resolved_model,
                size=settings["size"],
                style_id=resolved_style_id,
                upscale=settings["upscale"],
                style_reference_paths=reference_images,
                quiet=quiet,
                requests_log=requests_log,
            )
    else:
        print(f"Unsupported provider: {provider}. Only 'recraft' is supported.")
        return 1

    done = 0
    for name in names:
        prompt = (prompts_dir / f"{name}.md").read_text(encoding="utf-8").strip()
        dest = generate_one(name, prompt)
        if dest is None:
            continue
        _normalize_generated_png(dest, input_dir, name)
        done += 1

    # Write the queued requests to request.json for offline debugging.
    if quiet and requests_log:
        log_path = book_dir / "request.json"
        log_path.write_text(
            json.dumps(requests_log, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(
            f"QUIET — {len(requests_log)} request(s) written to {log_path}"
        )

    if dry_run:
        print(f"\nDry run complete — no requests sent ({len(names)} prompt(s) checked).")
    else:
        print(f"\nRegenerated {done}/{len(names)} image(s) in {input_dir}")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    book_dir = _resolve_book_dir(Path(args.book_dir))
    for name in ("work", "output", "qa"):
        d = book_dir / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    print(f"Cleaned work/, output/, qa/ in {book_dir}")
    print("input/ left untouched.")
    return 0


def cmd_create_style(args: argparse.Namespace) -> int:
    """Create a Recraft custom style from all images in the book's
    ``references/`` folder.

    Uploads every PNG/JPG/WEBP image in ``books/<name>/references/`` to
    Recraft's ``/v1/styles`` endpoint and saves the response (including the
    style ``id`` and the list of reference files) to ``style.json`` next to
    ``book.yaml``. Later ``generate``/``regenerate`` runs reuse this id
    instead of re-uploading the references on every request.
    """
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)

    images = stylemod.list_reference_images(book_dir)
    if not images:
        print("CREATE STYLE FAILED\n")
        print(f"No reference images found in {stylemod.references_dir(book_dir)}.")
        print("Drop PNG/JPG/WEBP files there and try again.")
        return 1

    total_kb = sum(p.stat().st_size for p in images) / 1024
    print(
        f"Creating style from {len(images)} reference image(s) in references/ "
        f"({total_kb:.0f} KB total)..."
    )
    response = stylemod.create_style(
        book_dir,
        model=args.model or "recraftv4_styles",
        match=args.match,
    )

    style_id = response.get("id")
    print(f"Style created: {style_id}")
    print(f"Saved to: {stylemod.style_json_path(book_dir)}")
    print("Future generate/regenerate runs will reuse this style id.")
    return 0


def cmd_cover(args: argparse.Namespace) -> int:
    """Build only the cover (cover.png, cover.pdf, cover_front.pdf) for a book.
    Does not rebuild the interior PDF or process interior pages."""
    book_dir = _resolve_book_dir(Path(args.book_dir))
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    input_dir = book_dir / "input"
    output_dir = book_dir / "output"
    work_dir = book_dir / "work"
    qa_dir = book_dir / "qa"

    # Idempotent rebuild: wipe generated dirs, never touch input/.
    for d in (work_dir, output_dir, qa_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)

    source_paths = imgmod.discover_images(input_dir)

    cover_path = None
    for name, target in (
        (config.cover_filename, "cover"),
    ):
        if not name:
            continue
        matches = [p for p in source_paths if p.name == name]
        if not matches:
            print("COVER BUILD FAILED\n")
            print(f"Configured cover image not found in {input_dir}:\n{name}")
            return 1
        cover_path = matches[0]
    source_paths = [p for p in source_paths if p not in [cover_path]] if cover_path else source_paths

    if cover_path is None:
        print("COVER BUILD FAILED\n")
        print(f"No cover image found in {input_dir}")
        return 1

    try:
        loaded_cover = imgmod.safe_open(cover_path)
    except imgmod.ImageDecodeError as e:
        print("COVER BUILD FAILED\n")
        print(f"Invalid cover image:\n{e.path.name}\n")
        print(f"Reason:\n{e.reason}")
        return 1

    # Covers ignore the extra interior inset, so measure their resolution
    # against the same margin the cover-processing step actually uses.
    issues = valmod.check_source_resolution(
        f"COVER: {cover_path.name}",
        loaded_cover.width,
        loaded_cover.height,
        replace(config, extra_safe_margin_in=0.0),
    )
    # Covers are full-bleed: the extra interior-edge inset must not apply.
    cover_w_px = config.width_px
    cover_h_px = config.height_px
    cover_resized = loaded_cover.image.resize(
        (cover_w_px, cover_h_px), Image.LANCZOS
    )
    # Add minimal white border only if image is smaller than canvas (shouldn't happen
    # with normal cover art, but safety net).
    if cover_resized.size[0] < cover_w_px or cover_resized.size[1] < cover_h_px:
        cover_canvas = Image.new("RGB", (cover_w_px, cover_h_px), (255, 255, 255))
        offset = ((cover_w_px - cover_resized.size[0]) // 2,
                  (cover_h_px - cover_resized.size[1]) // 2)
        cover_canvas.paste(cover_resized, offset)
        cover_resized = cover_canvas
    cover_processed = type('obj', (object,), {'image': cover_resized})()
    loaded_cover.image.close()
    cover_image = covermod.add_cover_text(cover_processed.image, config)
    cover_out_path = output_dir / "cover.png"
    cover_image.save(cover_out_path, format="PNG", dpi=(config.dpi, config.dpi))

    # Build cover PDF (wraparound back + spine + front with bleed)
    bleed_px = round(float(config.cover_bleed_in) * config.dpi)
    panel_w = config.width_px + bleed_px        # trim width + one outer bleed edge
    panel_h = config.height_px + 2 * bleed_px   # trim height + top + bottom bleed

    def _fit_panel(source: Image.Image) -> Image.Image:
        scale = max(panel_w / source.width, panel_h / source.height)
        resized_w = max(1, round(source.width * scale))
        resized_h = max(1, round(source.height * scale))
        scaled = source.resize((resized_w, resized_h), Image.LANCZOS)
        left = (resized_w - panel_w) // 2
        top = (resized_h - panel_h) // 2
        return scaled.crop((left, top, left + panel_w, top + panel_h))

    with Image.open(cover_out_path) as fh:
        titled = fh.convert("RGB")
    front_panel = _fit_panel(titled)
    front_bleed_path = work_dir / "cover_bleed.png"
    front_panel.save(front_bleed_path, format="PNG", dpi=(config.dpi, config.dpi))

    front_w_in = config.width_in + 2 * config.cover_bleed_in
    front_h_in = config.height_in + 2 * config.cover_bleed_in
    pdfmod.build_cover_pdf(front_bleed_path, output_dir / "cover_front.pdf", front_w_in, front_h_in)

    # Build wraparound cover PDF (back + spine + front)
    cover_back_path = None
    if config.cover_back_filename:
        back_matches = [p for p in source_paths if p.name == config.cover_back_filename]
        if back_matches:
            cover_back_path = back_matches[0]

    if cover_back_path is not None:
        try:
            loaded_back = imgmod.safe_open(cover_back_path)
        except imgmod.ImageDecodeError as e:
            print("COVER BUILD FAILED\n")
            print(f"Invalid back cover image:\n{e.path.name}\n")
            print(f"Reason:\n{e.reason}")
            return 1
        back_trim = loaded_back.image.convert("RGB").resize(
            (config.width_px, config.height_px), Image.LANCZOS
        )
        loaded_back.image.close()
        back_panel = _fit_panel(back_trim)
    else:
        # Use the front cover image for the back when no separate back cover is configured.
        back_panel = front_panel

    spine_in = float(config.spine_width_in)
    spine_px = round(spine_in * config.dpi)
    wrap_w = 2 * panel_w + spine_px       # = 2*trim + spine + 2*bleed
    wrap = Image.new("RGB", (wrap_w, panel_h), (255, 255, 255))
    wrap.paste(back_panel, (0, 0))
    wrap.paste(front_panel, (panel_w + spine_px, 0))
    # Give the narrow spine a calm colour sampled from the front edge.
    sample = front_panel.crop(
        (
            0,
            bleed_px,
            max(1, min(40, panel_w // 10)),
            panel_h - bleed_px,
        )
    )
    spine_rgb = tuple(int(v) for v in ImageStat.Stat(sample).mean)
    for x in range(panel_w, panel_w + spine_px):
        for y in range(panel_h):
            wrap.putpixel((x, y), spine_rgb)
    wrap_path = work_dir / "cover_wrap.png"
    wrap.save(wrap_path, format="PNG", dpi=(config.dpi, config.dpi))

    cover_w_in = 2 * config.width_in + config.spine_width_in + 2 * config.cover_bleed_in
    cover_h_in = config.height_in + 2 * config.cover_bleed_in
    pdfmod.build_cover_pdf(wrap_path, output_dir / "cover.pdf", cover_w_in, cover_h_in)

    # Validate the cover PDF
    cover_check = pdfmod.validate_pdf(output_dir / "cover.pdf", 1, cover_w_in, cover_h_in)
    if not (
        cover_check.exists
        and cover_check.opens
        and cover_check.page_count_matches
        and cover_check.all_pages_match_size
    ):
        issues.append(
            valmod.Issue(
                "ERROR",
                "cover_pdf_invalid",
                f"Cover PDF failed validation: {cover_check.error or 'unexpected page size/count'}",
            )
        )

    # Generate report
    from src import reporting
    reporting.write_report_json(
        qa_dir / "report.json",
        status="COVER_BUILD",
        pages_found=0,
        pages_processed=0,
        pages_failed=0,
        issues=issues,
        pdf_pages=0,
        expected_pdf_pages=0,
        trim_label=config.trim_label,
        dpi=config.dpi,
    )
    reporting.write_report_html(
        qa_dir / "report.html",
        title=config.title,
        status="COVER_BUILD",
        pages_found=0,
        pages_processed=0,
        pages_failed=0,
        issues=issues,
        pdf_pages=0,
        expected_pdf_pages=0,
        trim_label=config.trim_label,
        dpi=config.dpi,
        page_thumbnails=[],
    )

    print(f"Cover build complete:\n  Cover PNG: {cover_out_path}\n  Cover PDF: {output_dir / 'cover.pdf'}\n  Cover Front PDF: {output_dir / 'cover_front.pdf'}")
    return 0


def _add_generation_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--delay", type=float, default=2.0, help="Seconds between requests")
    parser.add_argument("--start", type=int, default=1, help="Resume from this page number (1-based)")
    parser.add_argument("--limit", type=int, default=None, help="Generate at most this many pages")
    parser.add_argument(
        "--include-cover", action=argparse.BooleanOptionalAction, default=True,
        help="Also generate prompts/cover.md (default: on; pass --no-include-cover to skip)",
    )
    parser.add_argument(
        "--skip-existing", action=argparse.BooleanOptionalAction, default=True,
        help="Skip pages already in input/ (default: on; pass --no-skip-existing to regenerate all)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Build requests but don't send them")
    parser.add_argument(
        "--quiet", action="store_true", help="Do not send requests; write them to request.json for debugging"
    )


def main() -> int:
    envfilemod.load_dotenv()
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

    p_prompts = sub.add_parser(
        "prompts", help="Generate per-page image-generation prompt scaffolds from book.yaml"
    )
    p_prompts.add_argument("book_dir")
    p_prompts.add_argument(
        "--force", action="store_true", help="Overwrite existing prompt files instead of skipping them"
    )
    p_prompts.add_argument(
        "--json-file",
        help="Path to a JSON file with one subject per page (a single response covering "
             "the whole book). Fills prompts/NNN.md instead of writing [SUBJECT] "
             "placeholders. Schema: {\"pages\": [{\"page\": 1, \"subject\": \"...\"}], "
             "\"cover\": {\"subject\": \"...\"}}",
    )
    p_prompts.set_defaults(func=cmd_prompts)

    p_regen_prompts = sub.add_parser(
        "regenerate-prompts",
        help=(
            "Re-fill specific prompt pages from a single JSON response "
            "(like `regenerate` does for images, but for prompt subjects)."
        ),
    )
    p_regen_prompts.add_argument("book_dir")
    p_regen_prompts.add_argument(
        "pages",
        nargs="+",
        help="Page numbers or names to re-fill (e.g. 25 cover cover_back)",
    )
    p_regen_prompts.add_argument(
        "--json-file",
        required=True,
        help="JSON file with one subject per page (a single response covering "
             "the whole book). Schema: {\"pages\": [{\"page\": 1, "
             "\"subject\": \"...\"}], \"cover\": {\"subject\": \"...\"}}",
    )
    p_regen_prompts.set_defaults(func=cmd_regenerate_prompts)

    p_metadata = sub.add_parser(
        "metadata", help="Generate metadata.md, a KDP listing crib sheet, from book.yaml"
    )
    p_metadata.add_argument("book_dir")
    p_metadata.add_argument(
        "--force", action="store_true", help="Overwrite an existing metadata.md instead of skipping it"
    )
    p_metadata.set_defaults(func=cmd_metadata)

    p_generate = sub.add_parser(
        "generate",
        help=(
            "Generate page images from prompts/ and download them into input/. "
            "The provider comes from book.yaml (currently 'recraft')."
        ),
    )
    p_generate.add_argument("book_dir")
    _add_generation_options(p_generate)
    p_generate.set_defaults(func=cmd_generate)

    p_regenerate = sub.add_parser(
        "regenerate",
        help=(
            "Re-generate one or more images from their prompt files, "
            "overwriting the corresponding files in input/ (e.g. a page "
            "that was drawn incorrectly)."
        ),
    )
    p_regenerate.add_argument("book_dir")
    p_regenerate.add_argument(
        "pages", nargs="+",
        help="Prompt names to redo, e.g. 025 cover (numbers may omit leading zeros)",
    )
    p_regenerate.add_argument(
        "--dry-run", action="store_true", help="Check prompt names without sending requests"
    )
    p_regenerate.add_argument(
        "--quiet", action="store_true", help="Do not send requests; write them to request.json for debugging"
    )
    p_regenerate.set_defaults(func=cmd_regenerate)

    p_clean = sub.add_parser("clean", help="Remove generated work/output/qa (never touches input/)")
    p_clean.add_argument("book_dir")
    p_clean.set_defaults(func=cmd_clean)

    p_create_style = sub.add_parser(
        "create-style",
        help="Create a Recraft custom style from the book's style reference and save it to style.json",
    )
    p_create_style.add_argument("book_dir")
    p_create_style.add_argument(
        "--model", default="recraftv4_styles", help="Recraft model for the style (default: recraftv4_styles)"
    )
    p_create_style.add_argument(
        "--match",
        choices=["flexible", "precise"],
        default="flexible",
        help="How closely to follow the reference (default: flexible)",
    )
    p_create_style.set_defaults(func=cmd_create_style)

    p_cover = sub.add_parser("cover", help="Build only the cover for a book without rebuilding the interior")
    p_cover.add_argument("book_dir")
    p_cover.set_defaults(func=cmd_cover)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
