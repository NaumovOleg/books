#!/usr/bin/env python3
"""
Тестовый скрипт: берёт одну фотографию, проходит через весь пайплайн
(плоскость → contain‑fit → (опционально) hollow‑fills) и сохраняет
результат в <book>/tmp/input/.

Пример вызова:
    python process_single_image.py books/my-book/input/example.png my-book
"""

import sys
from pathlib import Path
from PIL import Image

# ----------------------------------------------------------------------
# 1️⃣  Подготовка импорта кода проекта
# ----------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]          # /Users/oleg/Documents/projects/kdp

# Добавляем КОРЕНЬ проекта в PYTHONPATH, чтобы `src` был пакетом
sys.path.insert(0, str(PROJECT_ROOT))

# ----------------------------------------------------------------------
# 2️⃣  Вспомогательные функции
# ----------------------------------------------------------------------
def load_book_config(book_dir: Path):
    """
    Загружает полноценный BookConfig через официальную функцию load_config.
    """
    from src.config import load_config
    return load_config(book_dir)


def ensure_tmp_input_dir(book_dir: Path):
    """Создаёт <book>/tmp/input, если её ещё нет."""
    dest = book_dir / "tmp" / "input"
    dest.mkdir(parents=True, exist_ok=True)
    return dest


# ----------------------------------------------------------------------
# 3️⃣  Основная логика
# ----------------------------------------------------------------------
def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Обрабатывает одну фотографию через пайплайн KDP и сохраняет её в tmp/input/"
    )
    parser.add_argument("image_path", type=Path, help="Путь к изображению, которое нужно обработать")
    parser.add_argument("book_name", nargs="?", help="Имя книги (директория books/<book_name>). Если не указано – будет найдена автоматически")
    parser.add_argument("--dry-run", action="store_true", help="Только показать параметры, не сохранять файл")
    args = parser.parse_args()

    img_path = args.image_path.resolve()
    if not img_path.is_file():
        print(f"❌ Image not found: {img_path}")
        sys.exit(1)

    # Определяем директорию книги
    if args.book_name:
        book_dir = PROJECT_ROOT / "books" / args.book_name
    else:
        # ищем ближайший каталог, содержащий book.yaml
        parent = img_path.parent
        while parent != PROJECT_ROOT:
            if (parent / "book.yaml").is_file():
                book_dir = parent
                break
            parent = parent.parent
        else:
            print("❌ Could not locate book directory with book.yaml")
            sys.exit(1)

    if not book_dir.is_dir():
        print(f"❌ Book directory not found: {book_dir}")
        sys.exit(1)

    # Загружаем конфигурацию книги
    config = load_book_config(book_dir)

    # Если включена обработка hollow‑fills, гарантируем, что downscale = 1 (полное разрешение)
    if config.line_art.get("hollow_fills"):
        config.line_art["downscale"] = 1

    # Открываем изображение
    try:
        img = Image.open(img_path)
    except Exception as e:
        print(f"❌ Failed to open image: {e}")
        sys.exit(1)

    # Процессор pipeline
    try:
        from src.processing import process_image
        result = process_image(img, config)          # возвращает ProcessedPage
        processed_img = result.image
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        sys.exit(1)

    # Сохраняем в tmp/input, если не dry‑run
    if args.dry_run:
        print("✅ Dry‑run: параметры успешно проверены.")
        sys.exit(0)

    dest_dir = ensure_tmp_input_dir(book_dir)
    dest_path = dest_dir / f"processed_{img_path.name}"
    try:
        processed_img.save(dest_path)
        print(f"✅ Processed image saved to: {dest_path}")
    except Exception as e:
        print(f"❌ Failed to save processed image: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()