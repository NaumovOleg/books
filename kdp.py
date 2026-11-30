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

from PIL import Image

from src import config as cfgmod
from src import cover as covermod
from src import envfile as envfilemod
from src import firefly as fireflymod
from src import images as imgmod
from src import manifest as manifestmod
from src import metadata as metadatamod
from src import pdf as pdfmod
from src import processing as procmod
from src import prompts as promptsmod
from src import recraft as recraftmod
from src import reporting
from src import validation as valmod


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

    cover_path = None
    if config.cover_filename:
        matches = [p for p in source_paths if p.name == config.cover_filename]
        if not matches:
            print("BUILD FAILED\n")
            print(f"Configured cover image not found in {input_dir}:\n{config.cover_filename}")
            return 1
        cover_path = matches[0]
        source_paths = [p for p in source_paths if p != cover_path]

    pages_found = len(source_paths)

    if pages_found == 0:
        print("BUILD FAILED\n")
        print(f"No supported interior images found in {input_dir}")
        print(f"Supported formats: {', '.join(sorted(imgmod.SUPPORTED_EXTENSIONS))}")
        return 1

    cover_info = None
    if cover_path is not None:
        try:
            loaded_cover = imgmod.safe_open(cover_path)
        except imgmod.ImageDecodeError as e:
            print("BUILD FAILED\n")
            print(f"Invalid cover image:\n{e.path.name}\n")
            print(f"Reason:\n{e.reason}")
            return 1
        cover_processed = procmod.process_image(loaded_cover.image, replace(config, color_mode="rgb"))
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

    if config.output_zip and pdf_path.exists():
        zip_path = output_dir / "interior.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(pdf_path, arcname="interior.pdf")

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
    if config.cover_filename:
        source_paths = [p for p in source_paths if p.name != config.cover_filename]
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
    issues += valmod.check_prompt_coverage(book_dir / "prompts", len(source_paths))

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

    all_inputs = imgmod.discover_images(input_dir)
    n_interior = len(
        [p for p in all_inputs if not config.cover_filename or p.name != config.cover_filename]
    )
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
    book_dir = Path(args.book_dir)
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    created, skipped, total = promptsmod.generate_prompts(book_dir, config, force=args.force)
    cover_result = promptsmod.generate_cover_prompt(book_dir, config, force=args.force)

    print(f"Prompts: {created} created, {skipped} skipped (already existed), {total} total")
    if cover_result is not None:
        print(f"Cover prompt: {cover_result} -> {book_dir / 'prompts' / 'cover.md'}")
    print(f"Location: {book_dir / 'prompts'}")
    if not config.description:
        print(
            "Note: book.yaml has no 'description' set — prompts fall back to the "
            "title only. Add a description for more specific prompts."
        )
    _page_count_ambiguous_note(config)
    return 0


def cmd_metadata(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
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
    book_dir = Path(args.book_dir)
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
            **settings,
        )
    else:
        done = fireflymod.generate_book(
            book_dir,
            delay=args.delay,
            start=args.start,
            limit=args.limit,
            include_cover=args.include_cover,
            dry_run=args.dry_run,
        )

    if args.dry_run:
        print(f"\nDry run complete — no requests sent ({provider}).")
    else:
        print(f"\nGenerated {done} image(s) with {provider}.")
        print(f"Saved to: {book_dir / 'input'}")
    return 0


def cmd_regenerate(args: argparse.Namespace) -> int:
    """Re-generate specific page images (e.g. one drawn incorrectly)."""
    book_dir = Path(args.book_dir)
    _ensure_book_dirs(book_dir)
    config = cfgmod.load_config(book_dir)

    prompts_dir = book_dir / "prompts"
    names = _resolve_prompt_names(prompts_dir, args.pages)
    if names is None:
        return 1

    provider = config.generator_provider
    dry_run = args.dry_run
    input_dir = book_dir / "input"
    print(f"Provider: {provider} (from book.yaml: generate.provider)")

    if provider == "recraft":
        settings = recraftmod.settings_from_config(config)
        headers = None if dry_run else recraftmod.auth_headers()

        def generate_one(name: str, prompt: str) -> Path | None:
            return recraftmod.generate_one(
                name, prompt, input_dir, headers=headers, dry_run=dry_run, **settings
            )
    else:
        headers = None if dry_run else fireflymod.auth_headers()

        def generate_one(name: str, prompt: str) -> Path | None:
            return fireflymod.generate_one(
                name, prompt, input_dir, headers=headers, dry_run=dry_run
            )

    done = 0
    for name in names:
        prompt = (prompts_dir / f"{name}.md").read_text(encoding="utf-8").strip()
        dest = generate_one(name, prompt)
        if dest is None:
            continue
        _normalize_generated_png(dest, input_dir, name)
        done += 1

    if dry_run:
        print(f"\nDry run complete — no requests sent ({len(names)} prompt(s) checked).")
    else:
        print(f"\nRegenerated {done}/{len(names)} image(s) in {input_dir}")
    return 0


def cmd_firefly(args: argparse.Namespace) -> int:
    """Deprecated alias. The provider still comes from book.yaml."""
    print(
        "Note: `firefly` is a legacy command — the provider is read from "
        "book.yaml's generate.provider. Use `python kdp.py generate` instead."
    )
    return cmd_generate(args)


def cmd_clean(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir)
    for name in ("work", "output", "qa"):
        d = book_dir / name
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    print(f"Cleaned work/, output/, qa/ in {book_dir}")
    print("input/ left untouched.")
    return 0


def _add_generation_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--delay", type=float, default=2.0, help="Seconds between requests")
    parser.add_argument("--start", type=int, default=1, help="Resume from this page number (1-based)")
    parser.add_argument("--limit", type=int, default=None, help="Generate at most this many pages")
    parser.add_argument(
        "--include-cover", action=argparse.BooleanOptionalAction, default=True,
        help="Also generate prompts/cover.md (default: on; pass --no-include-cover to skip)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Build requests but don't send them")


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
    p_prompts.set_defaults(func=cmd_prompts)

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
            "The provider (recraft or firefly) comes from book.yaml."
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
    p_regenerate.set_defaults(func=cmd_regenerate)

    p_firefly = sub.add_parser(
        "firefly",
        help="Deprecated alias for `generate` — provider still comes from book.yaml.",
    )
    p_firefly.add_argument("book_dir")
    _add_generation_options(p_firefly)
    p_firefly.set_defaults(func=cmd_firefly)

    p_clean = sub.add_parser("clean", help="Remove generated work/output/qa (never touches input/)")
    p_clean.add_argument("book_dir")
    p_clean.set_defaults(func=cmd_clean)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
