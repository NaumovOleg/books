# Скрипты

Единая точка входа — `python kdp.py <команда> books/<книга>`. Других скриптов в
проекте нет: каждая строка таблицы ниже — это подкоманда `kdp.py`.

Справка: `python kdp.py --help` и `python kdp.py <команда> --help`.

## Все команды

| Команда | Что делает | Флаги и примечания |
|---|---|---|
| `prompts <book_dir>` | Создаёт заготовки промптов `prompts/001.md … NNN.md` и `cover.md` из `book.yaml` | `--force` перезаписывает промпты и удаляет пронумерованные файлы сверх нового `page_count` (по умолчанию — нет). При первом запуске создаёт `book.yaml` и папки `input/work/output/qa` |
| `generate <book_dir>` | Отправляет промпты выбранному провайдеру и скачивает картинки в `input/` | `--dry-run`, `--limit N`, `--start N` (продолжить со страницы N), `--delay S`, `--include-cover` / `--no-include-cover`. Провайдер — из `book.yaml` (`generate.provider`), модель/качество Recraft — из `.env`, флагов нет |
| `regenerate <book_dir> <страница...>` | Перегенерирует конкретные картинки из их промптов, перезаписывая `input/` | `--dry-run`. `25` найдёт `025.md`, `cover` — `cover.md`. Настройки те же, что у `generate` |
| `build <book_dir>` | Полный пайплайн: `input/` → `output/interior.pdf`, `cover.pdf` (разворот для KDP), `cover_front.pdf`, `cover.png`, `interior.zip`, `manifest.json`, `qa/` | Перед сборкой удаляет `work/`, `output/`, `qa/`. `input/` не трогает. Код 0 = PASS/WARNING, 1 = FAILED |
| `validate <book_dir>` | Проверяет исходники и уже собранный PDF, ничего не пересобирает | Только чтение; нужен существующий `book.yaml` |
| `status <book_dir>` | Показывает конфиг, количество страниц и последний статус QA | Только чтение; удобно вызывать до/после каждого шага |
| `metadata <book_dir>` | Пишет `books/<name>/metadata.md` — шпаргалку для формы KDP | `--force` перезаписывает существующий файл. Запускать после чистой сборки |
| `clean <book_dir>` | Удаляет `work/`, `output/`, `qa/` | `input/`, промпты и конфиг не трогает |
| `firefly <book_dir> [...]` | Устаревший алиас `generate` | Провайдер всё равно берётся из `book.yaml`; лучше использовать `generate` |\n| `process_single_image <image_path> [book_name]` | Тестовый скрипт, обрабатывает одну фотографию и сохраняет её в `tmp/input/` | `--dry-run` (опционально, пока не добавлен) |
| `python -m unittest discover tests` | Запускает тесты | Без сетевых вызовов, ~1 секунда |

## Флоу: каждый шаг вручную, по порядку

Пример использует `books/my-book` — подставьте свою папку.

### Шаг 0. Установка (один раз на машину)

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # только для generate / regenerate
```

В `.env` заполните токен выбранного провайдера (`RECRAFT_API_TOKEN` либо
`FIREFLY_CLIENT_ID` / `FIREFLY_CLIENT_SECRET`). Для Recraft там же лежат
`RECRAFT_MODEL`, `RECRAFT_UPSCALE`, `RECRAFT_IMAGE_SIZE`, `RECRAFT_STYLE_ID`
(скопируйте блок из `.env.example`; по умолчанию дешёвый 1K + crisp upscale).

### Шаг 1. Создать книгу и настроить `book.yaml`

```
mkdir -p books/my-book
python kdp.py prompts books/my-book
```

Первый запуск `prompts` создаёт `book.yaml`, папки и заготовки промптов.
Откройте `books/my-book/book.yaml` и задайте:

- `title`, `description`, `style` — содержание и стиль;
- `page_count.min` и `page_count.max` — оба равны точному числу страниц, например `40`;
- `cover: "cover.png"` — если нужна отдельная цветная обложка;
- `generate.provider: recraft` (или `firefly`) — только провайдер. Модель,
  размер, стиль и апскейл Recraft задаются в `.env` (дешёвый комбо: 1K + crisp
  upscale, ~$0.039 за страницу);
- `source_resolution` — минимальное эффективное DPI исходника на печатной
  области (по умолчанию 200, `warning`); старые 1K-страницы попадут в QA;
- `safe_margin_in: 0.25` и `extra_safe_margin_in: 0.05` — внутренний рисунок
  держится на 0.30 in от обреза (KDP требует минимум 0.25 in, запас 0.05 in
  защищает от ошибки проверки на самом краю); `cover_bleed_in: 0.125` — вылет
  обложки;
- `cover_back` — файл задней обложки в `input/` (пусто = белая), `cover_spine_in`
  (0 = авто) и `kdp.paper_type: white|cream|color` для ширины корешка;
- `cover_text` — название, которое будет нарисовано на обложке (`author: false`
  убирает имя автора с обложки);
- `line_art` — опционально: `enhance: true` делает линии чётче, если исходники
  низкого разрешения. `antialias_blur: 1.0` сглаживает ступеньки после порога,
  чтобы линии не выглядели пиксельными (0 = без сглаживания, больше — мягче).
  `unsharp_percent` лучше держать невысоким (60), иначе ступеньки возвращаются.
  Деталь не добавляется — убирается только размытие генератора.

После изменения числа страниц заново создайте промпты:

```
python kdp.py prompts books/my-book --force
```

`--force` перезаписывает промпты — используйте его только сейчас, до того,
как вписали конкретные сюжеты.

### Шаг 2. Заполнить промпты

В `prompts/001.md … NNN.md` (и `cover.md`) замените `[SUBJECT]` на конкретный
сюжет строки. Вручную или с помощью агента по `skills/generate-page-prompts.md`.
Проверка, что ничего не пропущено:

```
grep -R '\[SUBJECT' books/my-book/prompts/     # пусто = все заполнены
```

Если картинки уже есть свои — пропустите шаги 2–4, положите файлы в
`books/my-book/input/` и переходите к шагу 6.

### Шаг 3. Выбрать генератор

В `book.yaml`:

```yaml
generate:
  provider: recraft   # или firefly — единственное место переключения
```

Флага `--recraft` / `--firefly` больше нет. Качество Recraft — в `.env`:

```dotenv
RECRAFT_MODEL=recraftv4_1     # дешёвая 1K-модель ($0.035)
RECRAFT_UPSCALE=crisp         # + $0.004 => ~3018x4096 (~382 DPI)
RECRAFT_IMAGE_SIZE=3:4        # пусто = вывести из trim_size
RECRAFT_STYLE_ID=             # опциональный стиль
```

По умолчанию дешёвый комбо: `recraftv4_1` выдаёт 896x1216, затем crisp upscale
Recraft ($\approx$ 3018x4096, ~382 эффективных DPI на области 8.5x11 с отступом
0.30 in). Это $\approx$ $0.039 за страницу вместо $0.21 у 2K Pro. Сырой 1K без
апскейла (~113 DPI) `build`/`validate` помечают как `low_resolution`.
`RECRAFT_MODEL=recraftv4_1_pro` даёт нативный 2K, но в ~6 раз дороже.

### Шаг 4. Сгенерировать картинки

```
python kdp.py generate books/my-book --dry-run --limit 3   # проверка без запросов
python kdp.py generate books/my-book                       # весь комплект
```

Если генерация прервалась, продолжить с нужной страницы:

```
python kdp.py generate books/my-book --start 25
```

### Шаг 5. Исправить неудачную картинку (повторять по нужде)

```
python kdp.py regenerate books/my-book 25       # переделает prompts/025.md
python kdp.py regenerate books/my-book cover
python kdp.py regenerate books/my-book 025 031 --dry-run
```

Перезаписывается только указанный файл в `input/`; остальные страницы не
трогаются.

### Шаг 6. Собрать PDF

```
python kdp.py build books/my-book
```

Сборка читает `input/`, заново создаёт `work/`, `output/`, `qa/` и выдаёт
`output/interior.pdf`, `output/cover.pdf`, `output/interior.zip` (оба PDF),
`output/manifest.json`, `output/cover.png` (с надписью из `cover_text`) и
`output/cover_front.pdf` (только передняя сторона, для просмотра).
Внутренние страницы держатся на расстоянии `safe_margin_in +
extra_safe_margin_in` (0.25 + 0.05 = 0.30 in) от обреза — добавочные 0.05 in
нужны, чтобы строгая проверка KDP не ругалась на рисование по самой границе.
Обложка остаётся полнообъёмной (extra-отступ на неё не действует).
`cover.pdf` — полноценный разворот KDP: задняя сторона + корешок +
передняя, с вылетом 0.125 in по внешним краям. Для 40 страниц на белой бумаге
это размер **17.34×11.25 in** — именно то, что ждёт проверка KDP.

- код `0` — PDF готов (PASS или WARNING);
- код `1` — FAILED, годного файла нет.

### Шаг 7. Проверить результат

```
python kdp.py status books/my-book              # конфиг + последний QA
python kdp.py validate books/my-book            # проверка без пересборки
open books/my-book/qa/report.html               # миниатюры всех страниц
```

При WARNING/FAILED — вернитесь к шагу 5 (исправить страницу) или шагу 1
(исправить `page_count`) и пересоберите. Повторяйте, пока статус не станет
**PASS**.

### Шаг 8. Описание для KDP

```
python kdp.py metadata books/my-book
```

Пишет `books/my-book/metadata.md`. Делайте это только после чистой сборки —
иначе описание будет описывать не финальную книгу. Для написания текста
агентом есть `skills/generate-kdp-metadata.md`. Если поменяли `book.yaml`:

```
python kdp.py metadata books/my-book --force
```

### Шаг 9. Загрузка

Загрузите `output/interior.pdf` как manuscript и `output/cover.pdf` как обложку
на kdp.amazon.com — загружайте именно `cover.pdf`, не `cover.png` и не
`cover_front.pdf`. Это готовый разворот: передняя сторона + корешок + задняя
сторона. Без `cover_back` задняя сторона белая — это нормально для зоны штрихкода.
Если есть своя задняя обложка — положите файл в `input/` и укажите `cover_back`
в `book.yaml`. Ширина корешка считается из `kdp.paper_type` и числа страниц.

### Полная пересборка

```
python kdp.py clean books/my-book
python kdp.py build books/my-book
```

`clean` удаляет только `work/`, `output/`, `qa/` — исходники в `input/`
остаются.

## Куда что кладётся

```
books/my-book/
├── book.yaml          конфиг (всё, включая провайдера и текст обложки)
├── prompts/           промпты, по одному файлу на страницу
├── input/             исходные картинки (пишут только generate / regenerate)
├── work/pages/        промежуточные страницы (пересоздаются при build)
├── output/
│   ├── interior.pdf   ← manuscript для KDP
│   ├── cover.pdf      ← разворот KDP (17.34×11.25 для 40 стр.)
│   ├── cover_front.pdf ← только перед, для просмотра
│   ├── cover.png      ← та же обложка с надписью
│   ├── interior.zip   ← оба PDF внутри
│   └── manifest.json
└── qa/
    ├── report.json
    └── report.html
```

## Статусы сборки

- **PASS** — можно загружать.
- **WARNING** — PDF есть, но что-то требует внимания (дубли, почти пустая
  страница, апскейл). Смотрите `qa/report.html`.
- **FAILED** — битая картинка, неверное число страниц или ошибка PDF. Исправьте
  и пересоберите.
