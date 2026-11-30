# Scripts

Single entry point: `python kdp.py <command> books/<book>`

| Command | Что делает |
|---|---|
| `build <book_dir>` | Полный пайплайн для книги |
| `validate <book_dir>` | Проверить input/output без пересборки |
| `status <book_dir>` | Показать конфиг и статус последней сборки |
| `prompts <book_dir> [--force]` | Сгенерировать заготовки промптов из book.yaml |
| `metadata <book_dir> [--force]` | Сгенерировать metadata.md для KDP |
| `firefly <book_dir> [--delay --start --limit --no-include-cover --dry-run]` | Отправить промпты в Adobe Firefly API (нужны FIREFLY_CLIENT_ID/SECRET в .env) |
| `clean <book_dir>` | Удалить work/output/qa (input/ не трогает) |

Тесты: `pytest` (в `tests/`).
