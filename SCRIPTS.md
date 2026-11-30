# Scripts

Single entry point: `python kdp.py <command> books/<book>`

| Command | Что делает |
|---|---|
| `build <book_dir>` | Полный пайплайн для книги |
| `validate <book_dir>` | Проверить input/output без пересборки |
| `status <book_dir>` | Показать конфиг и статус последней сборки |
| `prompts <book_dir> [--force]` | Сгенерировать заготовки промптов из book.yaml |
| `metadata <book_dir> [--force]` | Сгенерировать metadata.md для KDP |
| `generate <book_dir> [--delay --start --limit --no-include-cover --dry-run]` | Сгенерировать страницы и скачать их в input/. Провайдер берётся из `generate.provider` в book.yaml (`recraft` или `firefly`) |
| `regenerate <book_dir> <страница...> [--dry-run]` | Перегенерировать конкретные картинки из prompts/ (например, `025 cover`), перезаписав input/. Провайдер и настройки — из book.yaml |
| `firefly <book_dir> [...]` | Устаревший алиас; лучше указать `generate.provider: firefly` в book.yaml |
| `clean <book_dir>` | Удалить work/output/qa (input/ не трогает) |

Тесты: `pytest` (в `tests/`).
