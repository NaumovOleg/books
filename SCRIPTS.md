# Скрипты

Единая точка входа — `python kdp.py <команда> books/<книга>`. Других скриптов в
проекте нет: каждая строка таблицы ниже — это подкоманда `kdp.py`.

Справка: `python kdp.py --help` и `python kdp.py <команда> --help`.

## Все команды

| Команда | Что делает | Флаги и примечания |
|---|---|---|
| `prompts <book_dir>` | Создаёт заготовки промптов `prompts/001.md … NNN.md` и `cover.md` из `book.yaml` | `--force` перезаписывает промпты и удаляет пронумерованные файлы сверх нового `page_count` (по умолчанию — нет). При первом запуске создаёт `book.yaml` и папки `input/work/output/qa` |
| `create-style <book_dir>` | Создаёт стиль Recraft из картинок в `references/` и сохраняет его `id` в `style.json` | `--model M` (по умолчанию `recraftv4_styles`), `--match flexible\|precise`. Загружает все PNG/JPG/WEBP из `books/<name>/references/` в Recraft `/v1/styles` |
| `generate <book_dir> [страница...]` | Отправляет промпты Recraft и скачивает картинки в `input/` | Без страниц — генерация всей книги. Со страницами — только указанные (как `regenerate`, в `input/`). `--dry-run`, `--limit N`, `--start N` (продолжить со страницы N), `--delay S`, `--include-cover` / `--no-include-cover`, `--quiet`, `--no-style`. Провайдер — из `book.yaml` (только `recraft`), модель/качество — из `.env`, стиль — из `style.json` или `references/` |
| `regenerate <book_dir> <страница...>` | Перегенерирует конкретные картинки в `input/` из их промптов | То же, что `generate <book_dir> <страница...>`. `25` найдёт `025.md`, `cover` — `cover.md`. `--dry-run`, `--quiet`, `--no-style`. Пишет в `input/`, не в `tmp/` |
| `build <book_dir> [страница...]` | Полный пайплайн: `input/` → `output/interior.pdf`, `cover.pdf` (разворот для KDP), `cover_front.pdf`, `cover.png`, `interior.zip`, `manifest.json`, `qa/` | Без страниц — собирает всю книгу в `output/`. Со страницами — только указанные, в `books/<имя>/tmp/` (`work/`, `output/`, `qa/` не затрагиваются). Перед полной сборкой удаляет `work/`, `output/`, `qa/`. `input/` не трогает. Код 0 = PASS/WARNING, 1 = FAILED |
| `validate <book_dir>` | Проверяет исходники и уже собранный PDF, ничего не пересобирает | Только чтение; нужен существующий `book.yaml` |
| `status <book_dir>` | Показывает конфиг, количество страниц и последний статус QA | Только чтение; удобно вызывать до/после каждого шага |
| `metadata <book_dir>` | Пишет `books/<name>/metadata.md` — шпаргалку для формы KDP | `--force` перезаписывает существующий файл. Запускать после чистой сборки |
| `clean <book_dir>` | Удаляет `work/`, `output/`, `qa/` | `input/`, промпты и конфиг не трогает |
| `python -m unittest discover tests` | Запускает тесты | Без сетевых вызовов, ~1 секунда |

## Стиль через references/ (новое)

Вместо одного параметра `style_reference` в `book.yaml`, все референс-картинки
теперь кладутся в папку `books/<имя>/references/`:

```
books/my-book/
├── references/
│   ├── ref-01.png   ← референс стиля 1
│   ├── ref-02.jpg   ← референс стиля 2
│   └── ref-03.webp  ← референс стиля 3 (до 10 шт., 64 МБ всего)
├── book.yaml
└── prompts/
```

Рабочий процесс для консистентного стиля на всех страницах:

1. Положите референс-картинки (PNG/JPG/WEBP) в `books/my-book/references/`
   (до 10 изображений, суммарно до 64 МБ, каждая до 20 МБ).
2. Создайте стиль один раз:
   ```
   python kdp.py create-style books/my-book
   ```
   Это загружает все картинки из `references/` в Recraft `/v1/styles`
   и сохраняет `style_id` в `books/my-book/style.json`.
3. Генерируйте страницы:
   ```
   python kdp.py generate books/my-book
   ```
   Каждый запрос передаёт сохранённый `style_id` — картинки не
   перезагружаются, за создание стиля не взимается повторная плата
   ($0.005 за запрос экономится).
4. Если добавили или убрали референсы — снова запустите `create-style`,
   чтобы обновить `style.json`.

Когда `references/` не пуст и `RECRAFT_MODEL` не задан в `.env`, конвейер
автоматически переключается на `recraftv4_styles` — dédiрованную модель
Recraft для консистентности стиля (1K, ~$0.035 за страницу).

## QUIET-режим (отладка без сетевых запросов)

Переменная окружения `QUIET=true` (или флаг `--quiet`) отключает отправку
запросов на сервер Recraft. Вместо этого все запросы сериализуются в
`books/<имя>/request.json`:

```
QUIET=true python kdp.py generate books/my-book
# или
python kdp.py generate books/my-book --quiet
python kdp.py regenerate books/my-book 25 --quiet
```

В `request.json` сохраняется массив объектов с `page`, `url`, `method`,
`headers`, `body`, `content_type`, `style_reference_files`, `model`, `size`,
`upscale` — можно проверить, какие бы запросы ушли, не тратя crédits Recraft.

## Флоу: каждый шаг вручную, по порядку

Пример использует `books/my-book` — подставьте свою папку.

### Шаг 0. Установка (один раз на машину)

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # только для generate / regenerate
```

В `.env` заполните `RECRAFT_API_TOKEN` (токен Recraft). Там же лежат
`RECRAFT_MODEL`, `RECRAFT_UPSCALE`, `RECRAFT_IMAGE_SIZE` (скопируйте блок
из `.env.example`; по умолчанию дешёвый 1K + crisp upscale).
`QUIET=true` включает отладочный режим без сетевых запросов.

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
- `generate.provider: recraft` — провайдер (сейчас только Recraft);
- `source_resolution` — минимальное эффективное DPI исходника на печатной
  области (по умолчанию 200, `warning`); старые 1K-страницы попадут в QA;
- `safe_margin_in: 0.25` и `extra_safe_margin_in: 0.05` — внутренний рисунок
  держится на 0.30 in от обреза (KDP требует минимум 0.25 in, запас 0.05 in
  защищает от ошибки проверки на самом краю); `cover_bleed_in: 0.125` — вылет
  обложки;
- `cover_back` — файл задней обложки в `input/` (пусто = белая), `cover_spine_in`
  (0 = авто) и `kdp.paper_type: white|cream|color` для ширины корешка;
- `cover_text` — название, которое будет нарисовано на обложке;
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
  provider: recraft
```

Флага `--recraft` / `--firefly` больше нет. Качество Recraft — в `.env`:

```dotenv
RECRAFT_MODEL=recraftv4_1     # дешёвая 1K-модель ($0.035)
RECRAFT_UPSCALE=crisp         # + $0.004 => ~3018x4096 (~382 DPI)
RECRAFT_IMAGE_SIZE=3:4        # пусто = вывести из trim_size
QUIET=true                    # опционально: не слать запросы, писать request.json
```

Если в `references/` есть картинки и `RECRAFT_MODEL` не задан, конвейер
сам переключится на `recraftv4_styles` для консистентности стиля.

### Шаг 4. Создать стиль (если нужна консистентность)

```
python kdp.py create-style books/my-book
```

Загружает все картинки из `references/` в Recraft `/v1/styles` и сохраняет
`style_id` в `style.json`. Можно указать `--match precise` для точного
следования стилю (по умолчанию `flexible`).

### Шаг 5. Сгенерировать картинки

```
python kdp.py generate books/my-book --dry-run --limit 3   # проверка без запросов
python kdp.py generate books/my-book                       # весь комплект
```

Если генерация прервалась, продолжить с нужной страницы:

```
python kdp.py generate books/my-book --start 25
```

### Шаг 6. Исправить неудачную картинку (повторять по нужде)

```
python kdp.py regenerate books/my-book 25       # переделает prompts/025.md
python kdp.py regenerate books/my-book cover
python kdp.py regenerate books/my-book 025 031 --dry-run
python kdp.py regenerate books/my-book 25 --quiet   # только запись в request.json
```

Перезаписывается только указанный файл в `input/`; остальные страницы не
трогаются. Стиль берётся из `style.json` (если есть) или из `references/`.
То же самое делает `python kdp.py generate books/my-book 25` — команды
`generate` (со страницами) и `regenerate` объединены и пишут в `input/`,
а не в `tmp/`.

### Шаг 7. Собрать PDF

```
python kdp.py build books/my-book
```

Без страниц собирается вся книга в `output/`. Если нужна только проверка
отдельных страниц, соберите их в `tmp/` (не трогая `output/`/`input/`):

```
python kdp.py build books/my-book 25 031      # только страницы 25 и 31 → tmp/pages/
python kdp.py build books/my-book cover        # только обложка → tmp/pages/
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

### Шаг 8. Проверить результат

```
python kdp.py status books/my-book              # конфиг + последний QA
python kdp.py validate books/my-book            # проверка без пересборки
open books/my-book/qa/report.html               # миниатюры всех страниц
```

При WARNING/FAILED — вернитесь к шагу 6 (исправить страницу) или шагу 1
(исправить `page_count`) и пересоберите. Повторяйте, пока статус не станет
**PASS**.

### Шаг 9. Описание для KDP

```
python kdp.py metadata books/my-book
```

Пишет `books/my-book/metadata.md`. Делайте это только после чистой сборки —
иначе описание будет описывать не финальную книгу. Для написания текста
агентом есть `skills/generate-kdp-metadata.md`. Если поменяли `book.yaml`:

```
python kdp.py metadata books/my-book --force
```

### Шаг 10. Загрузка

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
├── book.yaml          конфиг (всё, включая текст обложки)
├── references/        референс-картинки стиля (PNG/JPG/WEBP, до 10 шт.)
├── style.json         сохранённый style_id от create-style (после создания)
├── prompts/           промпты, по одному файлу на страницу
├── input/             исходные картинки (пишут только generate / regenerate)
├── tmp/pages/         выборочная сборка отдельных страниц (`build <страница...>`)
├── work/pages/        промежуточные страницы (пересоздаются при build)
├── output/
│   ├── interior.pdf   ← manuscript для KDP
│   ├── cover.pdf      ← разворот KDP (17.34×11.25 для 40 стр.)
│   ├── cover_front.pdf ← только перед, для просмотра
│   ├── cover.png      ← та же обложка с надписью
│   ├── interior.zip   ← оба PDF внутри
│   └── manifest.json
├── qa/
│   ├── report.json
│   └── report.html
└── request.json       сериализованные запросы (только при QUIET=true / --quiet)
```

## Статусы сборки

- **PASS** — можно загружать.
- **WARNING** — PDF есть, но что-то требует внимания (дубли, почти пустая
  страница, апскейл). Смотрите `qa/report.html`.
- **FAILED** — битая картинка, неверное число страниц или ошибка PDF. Исправьте
  и пересоберите.

## Обработка (перерисовка) одной картинки

Если нужна не вся книга, а только одна страница (или обложка), используйте
`regenerate` — он берёт промпт из `prompts/`, отправляет его генератору
(Recraft, провайдер из `book.yaml`) и перезаписывает **только** этот файл в
`input/`. Остальные страницы и папки `work/`/`output/` не трогаются.

```
python kdp.py regenerate books/<имя> <страница>
```

Примеры:

```
# одна страница — найдёт prompts/025.md и перезапишет input/025.png
python kdp.py regenerate books/my-book 25

# обложка — найдёт prompts/cover.md и перезапишет input/cover.png
python kdp.py regenerate books/my-book cover

# несколько страниц сразу
python kdp.py regenerate books/my-book 025 031

# проверка без отправки запросов (только какие промпты найдутся)
python kdp.py regenerate books/my-book 25 --dry-run

# без сети: записать быстрые запросы в request.json, не тратя кредиты
python kdp.py regenerate books/my-book 25 --quiet
```

Возвращаемый код `0` — изображение перегенерировано; код `1` — промпт не
найден или генератор вернул ошибку.

Отличие от `build`: `build` перерабатывает **все** картинки из `input/`
через конвейер (чёрно-белое, подгон под размер страницы, PDF) и не делает
AI-запросов. `regenerate` рисует заново конкретную картинку через генератор,
а потом её можно собрать в PDF обычным `build`.

## Сборка PDF из уже готовых картинок (build)

Когда все картинки уже лежат в `input/` (вы положили их сами или
перегенерировали через `regenerate`), запустите `build` — он не генерирует
ничего nouveau, а только перерабатывает то, что есть в `input/`, и собирает
PDF для KDP.

```
python kdp.py build books/<имя>
```

Что делает `build`:

- Читает все картинки из `books/<имя>/input/` (в т.ч. обложку `cover.png`, если задана в `book.yaml`).
- Превращает каждую в ч/б, подгоняет под размер страницы (trim size × DPI) с белыми полями по краям.
- Рисует название на обложке (если `cover_text.enabled`), собирает `cover.pdf` (разворот: задняя сторона + корешок + передняя с вылетом 0.125 in), `cover_front.pdf` и `cover.png`.
- Пишет `output/interior.pdf`, `output/interior.zip`, `output/manifest.json`.
- Проверяет всё и пишет `qa/report.json` + `qa/report.html`.

Примеры:

```
# собрать всю книгу в PDF
python kdp.py build books/christmas-girl-dog

# то же, но по краткому имени (папка books/ подставляется автоматически)
python kdp.py build christmas-forest-animals

# если сборка упала — исправить проблему в input/ (заменить плохую картинку)
# и снова запустить build (он пересоберёт всё заново, work/output/qa wipe)
python kdp.py clean books/christmas-girl-dog
python kdp.py build books/christmas-girl-dog
```

Коды возврата:

- `0` — PDF собран, статус PASS или WARNING. Можно загружать на KDP (проверьте `qa/report.html` перед загрузкой).
- `1` — FAILED: битая картинка, неверное число страниц или ошибка PDF. Исправьте и пересоберите.

После успешного `build` загружайте на kdp.amazon.com:

- `output/interior.pdf` — как manuscrit (внутренний блок).
- `output/cover.pdf` — как обложку (готовый разворот, а не `cover.png`).
