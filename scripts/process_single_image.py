#!/usr/bin/env python3
"""
Отладочный скрипт: пропускает одно изображение через общую логику пайплайна KDP
(загрузка через safe_open, process_image, валидация, сохранение в tmp/).

В отличие от старой версии, не дублирует логику пайплайна — вызывает общие
функции из src/: images.safe_open, processing.process_image, validation.*.

Примеры вызова:

    # Полный прогон: открыть → обработать → валидировать → сохранить в tmp/pages/
    python scripts/process_single_image.py books/my-book/input/025.png my-book

    # Только обработать и показать метрики (не сохранять)
    python scripts/process_single_image.py books/my-book/input/025.png my-book --step process

    # Только валидация (разрешение, blank, solid fill)
    python scripts/process_single_image.py books/my-book/input/025.png my-book --step validate

    # Сохранить под своим именем в другую папку
    python scripts/process_single_image.py books/my-book/input/025.png my-book \
        --out-dir books/my-book/tmp/pages --name page_025.png
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from PIL import Image

from src import config as cfgmod
from src import images as imgmod
from src import processing as procmod
from src import validation as valmod


def load_book_config(book_dir: Path) -> cfgmod.BookConfig:
    """Загружает BookConfig через официальную функцию load_config."""
    return cfgmod.load_config(book_dir)


def resolve_book_dir(image_path: Path, book_name: str | None) -> Path:
    """Определяет директорию книги.

    ``book_name`` может быть ``books/<name>``, просто ``<name>`` (разрешается в
    ``books/<name>``) или абсолютным/относительным путём — как в ``kdp.py``.
    Если не передан — ищется ``book.yaml`` вверх по дереву от изображения.
    """
    if book_name:
        p = Path(book_name)
        if not p.is_absolute() and len(p.parts) == 1:
            return PROJECT_ROOT / "books" / p
        return p
    parent = image_path.parent
    while parent != PROJECT_ROOT:
        if (parent / "book.yaml").is_file():
            return parent
        parent = parent.parent
    raise SystemExit(f"Could not locate book directory with book.yaml for {image_path}")


def step_process(img: Image.Image, config: cfgmod.BookConfig) -> procmod.ProcessedPage:
    """Общий шаг обработки страницы — вызывает processing.process_image."""
    return procmod.process_image(img, config)


def step_validate(
    src_path: Path,
    loaded: imgmod.LoadedImage,
    result: procmod.ProcessedPage,
    config: cfgmod.BookConfig,
) -> list[valmod.Issue]:
    """Общий шаг валидации — те же проверки, что делает build (разрешение, blank, solid fill)."""
    issues: list[valmod.Issue] = []
    issues += valmod.check_source_resolution(
        src_path.name, loaded.width, loaded.height, config
    )
    issues += valmod.check_blank_page(
        src_path.name, result.nonwhite_fraction, config
    )
    issues += valmod.check_solid_fill(
        src_path.name, result.solid_black_fraction, config
    )
    return issues


def step_save(
    result: procmod.ProcessedPage,
    out_dir: Path,
    out_name: str,
    config: cfgmod.BookConfig,
) -> Path:
    """Сохраняет обработанную страницу в out_dir/out_name с DPI из конфига."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / out_name
    result.image.save(out_path, format="PNG", dpi=(config.dpi, config.dpi))
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Пропускает одно изображение через общую логику пайплайна KDP."
    )
    parser.add_argument("image_path", type=Path, help="Путь к исходному изображению")
    parser.add_argument(
        "book_name",
        nargs="?",
        help="Имя книги (книга в books/<book_name>). Если не указано — ищется book.yaml вверх по дереву",
    )
    parser.add_argument(
        "--step",
        choices=["process", "validate", "save", "all"],
        default="all",
        help="Какую часть пайплайна выполнить (process | validate | save | all). По умолчанию all.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        help="Куда сохранить результат (по умолчанию <книга>/tmp/pages)",
    )
    parser.add_argument(
        "--name",
        help="Имя выходного файла (по умолчанию processed_<исходник>.png)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Только показать параметры, не сохранять файл",
    )
    args = parser.parse_args()

    img_path = args.image_path.resolve()
    if not img_path.is_file():
        print(f"❌ Image not found: {img_path}")
        sys.exit(1)

    book_dir = resolve_book_dir(img_path, args.book_name)
    if not book_dir.is_dir():
        print(f"❌ Book directory not found: {book_dir}")
        sys.exit(1)

    config = load_book_config(book_dir)

    # Открываем через общую safe_open (корректная обработка ImageDecodeError,
    # никогда не пишет обратно в исходник).
    try:
        loaded = imgmod.safe_open(img_path)
    except imgmod.ImageDecodeError as e:
        print(f"❌ Invalid image:\n{e.path.name}\nReason:\n{e.reason}")
        sys.exit(1)

    if args.step in ("process", "all"):
        result = step_process(loaded.image, config)
        print(
            f"✓ process: nonwhite={result.nonwhite_fraction:.4%} "
            f"solid_black={result.solid_black_fraction:.4%} "
            f"warnings={result.warnings}"
        )

    if args.step in ("validate", "all"):
        issues = step_validate(img_path, loaded, result if args.step in ("process", "all") else procmod.process_image(loaded.image, config), config)
        if issues:
            print("⚠ validation issues:")
            for i in issues:
                print(f"   [{i.level}] {i.code}: {i.message}")
        else:
            print("✓ validation: no issues")

    if args.step in ("save", "all"):
        if args.dry_run:
            print("✓ dry-run: would save, skipping")
        else:
            out_dir = args.out_dir or (book_dir / "tmp" / "pages")
            out_name = args.name or f"processed_{img_path.stem}.png"
            out_path = step_save(
                result if args.step in ("process", "all") else procmod.process_image(loaded.image, config),
                out_dir,
                out_name,
                config,
            )
            print(f"✓ saved -> {out_path}")

    loaded.image.close()


if __name__ == "__main__":
    main()
