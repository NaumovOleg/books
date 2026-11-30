# Scripts

Single entry point: `python kdp.py <command> books/<book>`

| Command | Что делает |
|---|---|
| `build <book_dir>` | Полный пайплайн для книги |
| `validate <book_dir>` | Проверить input/output без пересборки |
| `status <book_dir>` | Показать конфиг и статус последней сборки |
| `prompts <book_dir> [--force]` | Сгенерировать заготовки промптов из book.yaml |
| `metadata <book_dir> [--force]` | Сгенерировать metadata.md для KDP |
| `generate <book_dir> [--recraft \| --firefly] [--delay --start --limit --no-include-cover --dry-run]` | Сгенерировать страницы и скачать их в input/. По умолчанию Recraft (нужен RECRAFT_API_TOKEN в .env), `--firefly` — Adobe Firefly |
| `firefly <book_dir> [...]` | Старый алиас для `generate --firefly` |
| `clean <book_dir>` | Удалить work/output/qa (input/ не трогает) |

Тесты: `pytest` (в `tests/`).
