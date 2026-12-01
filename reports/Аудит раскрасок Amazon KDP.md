# Аудит раскрасок Amazon KDP: что продавать, в каком формате и как запускать

## Оглавление

- [Краткое резюме](#краткое-резюме)
- [1. Рыночные данные и как читать BSR/продажи](#1-рыночные-данные-и-как-читать-bsrпродажи)
- [2. Формат, число страниц и экономика](#2-формат-число-страниц-и-экономика)
- [3. Темы и ниши: ранжированный выбор](#3-темы-и-ниши-ранжированный-выбор)
- [4. Спецификация стиля и качества иллюстраций](#4-спецификация-стиля-и-качества-иллюстраций)
- [5. Листинг, SEO, цена, отзывы и реклама](#5-листинг-seo-цена-отзывы-и-реклама)
- [6. Риски соответствия и качества](#6-риски-соответствия-и-качества)
- [7. Пошаговый план запуска под этот репозиторий](#7-пошаговый-план-запуска-под-этот-репозиторий)
- [8. Что остаётся неопределённым](#8-что-остаётся-неопределённым)
- [9. Источники](#9-источники)

## Краткое резюме

**Рекомендуемая спецификация продукта (консервативный старт для инди-издателя, Amazon US, декабрь 2026):** paperback 8.5×11 in, чёрно-белый interior на белой бумаге, **100 страниц** (≈48–50 односторонних раскрасочных дизайнов + титул/тестовая страница/оборотные пустые страницы), без bleed, single-sided макет, цена листинга **$9.99**, аудитория — взрослые/подростки, стиль **bold & easy / cozy** с узким микроповоротом (не «generic cozy», а конкретная сцена/аудитория), серия из 3+ книг под одним брендом. При печати large-trim B&W $2.84 за 24–110 страниц и ставке роялти 60% при $9.99 роялти составит **$3.15 за продажу** на Amazon.com до рекламы, налогов и возвратов ([KDP Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), доступ 01.12.2026; [KDP Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), доступ 01.12.2026; расчёт автора отчёта).

**Топ-3 темы для старта (по соотношению спрос/вход/риск, на основе снимков 2026 года):**

| Приоритет | Тема | Почему | Главный риск |
|---|---|---|---|
| 1 | **Cozy bold & easy с микроповоротом** (например, cosy bakery, cozy reading nooks, cozy Japan/Japandi, коты в уютных сценах) | Самая крупная группа взрослого топа: 29/76 реальных раскрасок в топ-100 grown-ups были cozy/cute/bold-and-easy; все 2024–2026 ([Midas Tools, снимок 30.10.2026](https://midastools.co/blog/kdp-coloring-book-market-saturated-2026)). | Прямой вход в generic «cozy» почти закрыт: медиана ~6 700 отзывов, 0 новичков в топ-10 по запросу ([Midas Tools, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026)). |
| 2 | **Детские грузовики/строительная техника, 2–6 лет** | Самый чистый проход в срезе 26 ниш: медианный BSR топ-10 #30 133, 5 из 9 топ-книг — новички с <100 отзывов ([Midas Tools, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026)). | Детская полка частично занята лицензиями; нужна чёткая возрастная метка и простой стиль. |
| 3 | **Large print / seniors / dementia-friendly (уютные или цветочные сцены)** | Сильный спрос и ценовая толерантность: медианный BSR #9 701 при 40 000+ результатов; примеры цен $9.99–$14.99 ([Midas Tools, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [Amazon listing](https://amazon.com/Relaxation-Coloring-Adults-Seniors-Large/dp/B0F7XJ1739), доступ 2026). | Конкуренция высокая, лишь 2 новичка из 10; качество линий и размер областей критичны. |

**Самый важный коммерческий инсайт:** в раскрасках KDP маржа определяется не «красивой ценой», а **порогом роялти и плоской зоной печати**. На Amazon.com цена $9.98 даёт 50% роялти, а $9.99 — 60%; для 8.5×11 B&W 24–110 страниц печать плоская ($2.84), поэтому **$9.99 и 100–110 страниц** — это не эстетический выбор, а точка, где юнит-экономика и ожидания покупателя совпадают ([KDP Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), доступ 01.12.2026; [KDP Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), доступ 01.12.2026).

## 1. Рыночные данные и как читать BSR/продажи

### Что видно в публичных данных

Amazon публично показывает **ранги и полки**, а не продажи. Для аудита рынка полезны три слоя данных: снимки Best Sellers/подкатегорий, снимки New Releases/Movers & Shakers и оценки BSR→sales от сторонних инструментов. Ни один из этих слоёв не равен «реальным unit sales» ([KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140), доступ 01.12.2026).

| Сигнал | Что показывает | Сильная сторона | Главная ловушка |
|---|---|---|---|
| BSR в Books / подкатегории | Относительную недавнюю и историческую активность продаж | Хорош для сравнения книг в одной категории/формате/маркетплейсе/дне | Не абсолютные продажи; не сравним между категориями ([KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140), доступ 01.12.2026). |
| Best Sellers top-100 | Текущую концентрацию спроса и брендов | Показывает, кто реально занимает полку | Снимок быстро устаревает; сезон искажает картину ([CrayonForge, снимок 06.11.2026](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/), 11.11.2026). |
| New Releases / Movers & Shakers | Оборачиваемость и вход новичков | Показывает, есть ли «окно» для новых книг | Launch-spike ≠ устойчивый спрос ([KDPTop, 31.10.2026](https://kdptop.com/blog/arts-music-photography-breakouts-week/); [KDPTop, 23.11.2026](https://kdptop.com/blog/arts-music-photography-breakout-books/)). |
| Сторонние BSR→sales калькуляторы | Порядок величины | Помогают грубо оценить потолок | Модельная оценка; Amazon формулу не публикует ([KDP Quick Scout, 09.10.2026](https://www.kdpquickscout.com/blog/kdp-sales-estimates-accuracy/)). |

### Наблюдаемые рыночные факты (датированные снимки)

Снимок CrayonForge от **06.11.2026** (SerpApi, воспроизводимый CSV) показывает поляризованный рынок: во взрослом топ-100 было **42 независимо изданных книги из 100**; лидеры имели BSR **#21–#77 в Books**, но у многих подкатегорий медианный BSR топ-50 был уже **5 435–51 436**. Взрослый топ-100 был смещён в cozy/bold-and-easy: **29 книг** использовали этот формат, и **все они вышли в 2024–2026**; также было 10 color-by-number (6 из них 2026), 7 цитатных, 6 large-print simple (4 в топ-30, лучший BSR 77) ([CrayonForge, метод и CSV](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/), 11.11.2026; [CSV 06.11.2026](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/amazon-coloring-bestsellers-2026-11-06.csv)).

В детском топ-100 картина другая: **23/100 — лицензионные бренды**, **16/100 — indie**; у indie медиана 107 страниц, 12 из 16 — 8.5×11, 12 из 16 — 100–110 страниц. Это подтверждает, что детская полка труднее для «общей» раскраски, но проходима через узкую аудиторию/формат (toddler, dot markers, scissor skills) ([CrayonForge, 11.11.2026](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/)).

Модельные оценки KDPTop подчёркивают концентрацию: Painting — оценочная выручка топ-100 **$91 542/мес**, **топ-10 = 65%**, медианная цена **$9.99**, **55% indie в топ-100, но 88% indie в New Releases**; Religious & Inspirational — **$173 571/мес**, топ-10 = 43%, 31% indie в топ-100 и 73% в новинках ([KDPTop: Painting](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/), 20.11.2026, обновлено 29.11.2026; [KDPTop: Religious](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/), 15.11.2026). Эти цифры полезны как порядок величины, но KDPTop сам заявляет точность **±30% на книгу** — это оценка, не факт Amazon.

### Как интерпретировать BSR правильно

KDP прямо предупреждает: Sales Rank основан на активности покупателей относительно других книг, обновляется минимум раз в день, видимые изменения могут занимать до 2 дней, а **мониторинг BSR — неточный способ отслеживать активность или сравнивать категории**. У низкообъёмной книги одна продажа может резко сдвинуть ранг; у форматов (paperback/ebook/hardcover) ранги разные, но Books category rank агрегирует активность всех форматов ([KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140), доступ 01.12.2026; [KDP Timelines](https://kdp.amazon.com/en_US/help/topic/G202173620), доступ 01.12.2026).

**Практическое правило для аудита:** сравнивать только книги одного формата, одной подкатегории, одного маркетплейса, в один день, и делать выводы в форме «сильнее/слабее/порядок величины», а не «X продаж в месяц». Для своей книги единственный надёжный источник unit sales — KDP Reports; для чужой — только грубый диапазон ([KDP Quick Scout, 09.10.2026](https://www.kdpquickscout.com/blog/kdp-sales-estimates-accuracy/); [PublishFlow, 31.10.2026](https://publishflow.ai/knowledge-hub/blog/why-bsr-sales-estimates-are-wrong/)).

### Жёсткие сигналы спроса vs шум

| Жёсткий сигнал | Шум / слабый сигнал |
|---|---|
| Несколько книг с низким BSR в одной узкой подкатегории, стабильные отзывы, похожий формат | Один вирусный New Release со скачком BSR |
| Медианный BSR топ-20/50 подкатегории ниже, чем в соседней | Большое число результатов поиска само по себе |
| Повторяющиеся форматы у независимых бестселлеров (single-sided, 8.5×11, bold & easy) | Случайный кейс «я заработал $X» без верифицируемого отчёта |
| Официальные правила KDP/стоимость печати | «Секретные» лимиты/хитрости из форумов без первичного источника |

Концентрация рынка высока: Coco Wyo занимал примерно **25% всех раскрасок, проданных в США в 2026 году** по данным Circana BookScan, цитируемым Publishers Weekly; при этом рынок детских coloring/activity в США вырос до **16.7 млн экземпляров в 2025 году (+18%)** ([Publishers Weekly, 14.08.2026](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101056-hot-activity-book-sector-offers-screen-free-fun.html); [Circana/Publishers Weekly, 09.01.2026](https://www.publishersweekly.com/pw/by-topic/industry-news/financial-reporting/article/99417-print-book-sales-rose-slightly-in-2025.html)). Вывод: спрос есть, но «generic copycat» конкурирует с брендами и лицензиями.

## 2. Формат, число страниц и экономика

### Официальные KDP-факты, которые нельзя игнорировать

| Параметр | Официальный факт | Источник |
|---|---|---|
| Trim sizes | KDP поддерживает фиксированный список trim sizes, включая 8.5×11, 8.5×8.5, 6×9 и др. | [KDP Trim Size](https://kdp.amazon.com/en_US/help/topic/G201834180), доступ 01.12.2026 |
| Bleed | 0.125" на внешние края; при включённом bleed файл должен быть больше trim | [KDP Trim/Bleed/Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6), доступ 01.12.2026 |
| Margins / gutter | Внутренние поля зависят от страницы и bleed; gutter растёт с толщиной книги | [KDP Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6), доступ 01.12.2026 |
| DPI | Все изображения минимум 300 DPI | [KDP Manuscript/PDF/Image](https://kdp.amazon.com/en_US/help/topic/G202145060), доступ 01.12.2026 |
| Роялти paperback | 60% минус печать для фиксированного ценового диапазона; 50% минус печать ниже порога; US: 50% при списочной цене ≤ $9.98 и 60% при ≥ $9.99 | [KDP Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), доступ 01.12.2026 |
| Стоимость печати | Зависит от marketplace, trim size, ink/paper, page count; B&W large trim 24–110 стр. — fixed cost, далее per-page | [KDP Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), доступ 01.12.2026 |
| Spine text | Текст на корешке разрешён не для всех тонких книг; на KDP-страницах есть расхождение формулировок 79/80 страниц — безопасно планировать ≥80 | [KDP Cover Creator](https://kdp.amazon.com/en_US/help/topic/G201953020), доступ 01.12.2026; противоречие отмечено в notes/format_pages_specs.md |

### Расчёт роялти (Amazon.com, B&W, white paper, large trim 8.5×11)

Ниже — **арифметика по официальным тарифам KDP**, проверенная по notes; это не «данные Amazon о доходах», а расчёт. Формула: `royalty = royalty_rate * list_price - print_cost`. Для large trim B&W на Amazon.com печать: **24–110 стр. = $2.84 fixed**; **111+ стр. = $1.00 + $0.017 * page_count** ([KDP Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), доступ 01.12.2026; [KDP Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), доступ 01.12.2026).

| Страниц | Print cost | $7.99 (50%) | $8.99 (50%) | $9.99 (60%) | $10.99 (60%) | Вывод |
|---:|---:|---:|---:|---:|---:|---|
| 60 | $2.84 | $1.16 | $1.66 | **$3.15** | $3.75 | Дёшево печатать, но ощущается тонкой |
| 80 | $2.84 | $1.16 | $1.66 | **$3.15** | $3.75 | Хороший баланс ценности/маржи |
| 100 | $2.84 | $1.16 | $1.66 | **$3.15** | $3.75 | Сильная ценность, та же маржа |
| 110 | $2.84 | $1.16 | $1.66 | **$3.15** | $3.75 | Верх плоской зоны печати |
| 120 | $3.04 | $0.96 | $1.46 | $2.95 | $3.55 | Маржа падает на $0.20 при $9.99 |
| 150 | $3.55 | $0.45 | $0.95 | $2.44 | $3.04 | Уже нужна причина для более высокой цены |

**Конфликт/нюанс:** онлайн-калькуляторы иногда расходятся на границе 110 страниц на несколько центов. Консервативное правило — считать **110 страниц последней безопасной плоской точкой** и не планировать бизнес-модель «впритык» к порогу ([BookPrint Tools, доступ 01.12.2026](https://bookprinttools.com/calculators/book-printing-cost-calculator/), расхождение отмечено в notes/market_economics.md).

### Формат: 8.5×11 vs 8.5×8.5 vs 6×9

| Формат | Плюсы | Минусы | Когда выбирать |
|---|---|---|---|
| **8.5×11** | Максимальная область рисования; доминирует у детских indie (12/18 в срезе Midas, 67%); привычен покупателю | Large trim = дороже regular; квадратный «cozy» тренд визуально иной | Детские книги, large print, activity, когда важна площадь страницы ([Midas Tools, 08.11.2026](https://www.midastools.co/blog/best-selling-kids-coloring-books-amazon-2026)) |
| **8.5×8.5** | Очень силён во взрослом cozy/bold-easy; 64% top-50 взрослых по JMC Colors; та же flat print cost, что 8.5×11 | Меньше площадь; не стандарт для детских activity | Взрослый cozy/cute/gift ([JMC Colors, June 2025](https://jmccolors.com/blogs/coloring-book-guides/amazon-coloring-book-trends-june-2025)) |
| **6×9** | Regular trim дешевле на печати ($2.30 fixed 24–110) | Слишком мал для большинства раскрасок; хуже воспринимается как colouring book | Почти никогда для классической раскраски; только если осознанный компактный формат |

**Консервативная рекомендация:** если книга детская, large-print или «рабочая тетрадь-раскраска» — **8.5×11**. Если взрослый cozy/gift — **8.5×8.5** допустим и часто лучше соответствует ожиданию, но для текущего репозитория/шаблонов проще стартовать с 8.5×11, потому что дефолтный `trim_size` уже 8.5×11.

### Сколько страниц: tradeoff, а не миф

| Вариант | Что получает покупатель | Маржа при $9.99 (8.5×11 B&W) | Риск |
|---|---|---:|---|
| 40 designs / 80–84 printed pages | Быстрое завершение, современный adult cozy формат | $3.15 | Может ощущаться «дорого за тонкую книгу» в не-cozy нишах |
| **50 designs / ~100–104 pages** | Сильная воспринимаемая ценность, укладывается в flat print | **$3.15** | Нужно выдержать качество на всех страницах |
| 60 designs / ~120 pages | Больше контента | $2.95 | Маржа ниже; выше риск повторов/ filler |
| 100+ printed pages, double-sided kids | «Толстая» детская книга | $3.15 до 110 | Маркеры проступают; жалобы на bleed-through |

Данные по рынку конфликтуют по «норме»: взрослые bestsellers сместились к **40 designs / ~80 страницам** ([JMC Colors, June 2025](https://jmccolors.com/blogs/coloring-book-guides/amazon-coloring-book-trends-june-2025); [InkChamps, May 2026](https://inkchamps.com/blog/500-coloring-books-analyzed-top-kdp-niches-2026)), тогда как независимые детские bestsellers имеют медиану **106 страниц** ([Midas Tools, 08.11.2026](https://www.midastools.co/blog/best-selling-kids-coloring-books-amazon-2026)). Конфликт объясним аудиторией: взрослый покупатель ценит «завершённость» и single-sided качество, детский — «толстую книгу за $9.99».

**Консервативная рекомендация:** **100 страниц, single-sided, ~48–50 уникальных дизайнов**. Это сохраняет $3.15 роялти, даёт ощущение ценности, оставляет запас под титул/тест/blank backs и не пересекает рискованный порог 111+.

## 3. Темы и ниши: ранжированный выбор

Ниже — ранжирование для нового/небольшого инди-издателя на Amazon US. Оценки спроса/конкуренции — синтез датированных снимков, не официальная статистика Amazon. «Вход» означает реальную возможность новичка попасть в органическую выдачу без бренда/лицензии.

| Ранг | Ниша / тема | Спрос | Конкуренция | Вход новичку | Аудитория | Сезонность | Цена/формат сигнал | Доказательства | Рекомендация |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | Cozy bold & easy с узким углом (bakery, reading nook, cozy Japan, cozy pets) | Высокий | Высокая в generic, средняя в микроугле | Средний | Взрослые/тинейджеры, подарок, стресс-снятие | Низкая/средняя; пики Q4 | $9.99, 8.5×8.5 или 8.5×11, 40–50 designs | [Midas Tools top-100, 30.10.2026](https://midastools.co/blog/kdp-coloring-book-market-saturated-2026); [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [PW, 14.08.2026](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101056-hot-activity-book-sector-offers-screen-free-fun.html) | **Лучший старт**, если есть чёткий угол и единый стиль |
| 2 | Детские trucks/construction, возраст 2–6 | Средне-высокий | Низкая/средняя | Высокий | Родители, подарки, дошкольники | Низкая | $9.99, 8.5×11, 100–110 стр. | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [Midas kids, 08.11.2026](https://www.midastools.co/blog/best-selling-kids-coloring-books-amazon-2026) | **Лучший детский вход** |
| 3 | Large print для seniors / dementia-friendly | Средне-высокий | Высокая | Средний | Пожилые, caregivers, подарки | Низкая | $9.99–$14.99, 8.5×11, очень простые формы | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026) | Хорошо, если реально проектировать под слабое зрение |
| 4 | Детские динозавры с возрастом в заголовке | Средний | Средняя | Средний | Дети 3–8, подарок | Низкая | $7.99–$9.99, 8.5×11 | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [KDP Coloring Book Studio, 27.09.2026](https://kdpcoloringbook.com/en/blog/coloring-book-niches-that-sell-kdp) | Хороший evergreen, но нужен угол |
| 5 | Рождество/зима с узкой аудиторией | Очень высокий в сезон | Высокая в generic, средняя в узком угле | Средний только до дедлайна | Подарки, семьи, взрослые | Очень высокая (Q4) | $9.99, 100–108 стр. | [Midas Christmas, 31.10+14.11.2026](https://midastools.co/blog/too-late-christmas-coloring-book-kdp-2026); [KDPTop keyword, 29.11.2026](https://kdptop.com/research/keywords/christmas-coloring-book/) | Публиковать к авг-сент; в декабре поздно |
| 6 | Cute-creepy / spooky-cute (без брендов) | Средний | Средняя | Средний | Тинейджеры/взрослые, Хэллоуин | Пик на Хэллоуин | $9.99 | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [RankForged, 10.11.2026](https://rankforged.com/keywords/coloring-book) | Нишево, но нужно избегать IP |
| 7 | Капибара / аксолотль / kawaii micro-animals | Низкий-средний | Низкая | Средний | Дети/тинейджеры/кавайи-аудитория | Низкая | $8.99–$9.99 | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026) | Можно тестировать, но потолок меньше |
| 8 | Монохром / color-by-number / tracing | Средний, растущий формат | Низкая/средняя | Средний | Взрослые, ищущие новизну | Низкая | $9.99–$24.90 | [Midas Hot New Releases, 16.11.2026](https://midastools.co/blog/amazon-coloring-book-new-releases-2026) | Интересно, но другая производственная логика |
| 9 | Мандалы / generic flowers / generic animals | Высокий спрос | Очень высокая | Низкий | Широкая | Низкая | $7.99–$9.99 | [Midas niches, 04.11.2026](https://midastools.co/blog/best-coloring-book-niches-kdp-2026); [Book Bolt, 16.08.2023](https://bookbolt.io/how-to-create-pod-adult-coloring-books-for-stress-relief-using-book-bolt/) | **Избегать как generic вход**; возможен только узкий угол |
| 10 | Лицензия-подобные/fandom/IP-идеи (Disney, anime characters, бренды) | Видимый высокий спрос | Нерелевантно для инди | Нулевой/опасный | Дети/фаны | Разная | — | [KDP IP FAQ](https://kdp.amazon.com/en_US/help/topic/G200672400), доступ 2026; [Midas kids, 08.11.2026](https://www.midastools.co/blog/best-selling-kids-coloring-books-amazon-2026) | **Не делать** |

### Как выбирать между evergreen и трендом

**Evergreen** — это не «мандалы вообще», а повторяемая потребность: дети 2–6, динозавры, грузовики, large print, цветы для seniors, простые уютные сцены. **Тренд** — текущий визуальный язык или формат: cozy/bold-easy, monochrome, spooky-cute, capybara. Тренд даёт скорость, evergreen — срок жизни. Консервативная стратегия: **evergreen-аудитория + трендовый стиль + узкий угол**. Например, «cozy bakery for adults and teens» использует cosy/bold-easy тренд, но опирается на вечнозелёную тему еды/уютных сцен.

Сезонность резкая: Google/Semrush оценка для "coloring book" в США — **26 000 запросов в апреле 2026** против **57 000 в ноябре/декабре 2025**; "christmas coloring book" по оценке KDPTop дал **+113.9% MoM** в октябре 2026 и 51 853 поиска/5 626 покупок (оценка, не официальная Amazon метрика) ([KWS Trends, 13.11.2026](https://www.kwstrends.com/keywords/us/coloring-book); [KDPTop keyword, 29.11.2026](https://kdptop.com/research/keywords/christmas-coloring-book/)). Сезонную книгу нужно загружать **за 2–3 месяца до пика**, не в месяц пика ([KDP Coloring Book Studio, 18.10.2026](https://kdpcoloringbook.com/en/blog/holiday-coloring-book-kdp-timing-plan-a-seasonal-launch-calendar); [Midas Christmas, 14.11.2026](https://midastools.co/blog/too-late-christmas-coloring-book-kdp-2026)).

## 4. Спецификация стиля и качества иллюстраций

### Базовый art spec (print-ready)

| Параметр | Рекомендация | Почему | Источник |
|---|---|---|---|
| Внутренний формат | PDF, single page, no 2-up spreads | KDP требует одностраничный interior; spreads запрещены | [KDP Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950), доступ 01.12.2026 |
| Разрешение | **300 DPI минимум** на финальном размере | KDP минимум; ниже 200 DPI — риск low-res | [KDP Format Images](https://kdp.amazon.com/en_US/help/topic/G202169030), доступ 01.12.2026 |
| Цветовой режим | Grayscale / pure B&W line art для interior | Раскраска печатается ч/б; RGB→print может дать грязные края | [BookCoversLab, 2026](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI, 2026](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books) |
| Фон | Чистый белый | Серые заливки и фон ухудшают печать и впечатление | [Book Illustration AI, 2026](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books) |
| Поля | Safe margin ≥0.25" от trim; в репозитории по умолчанию 0.25"+0.05" | KDP проверяет margins; запас снижает риск rejection | [KDP Trim/Bleed/Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6), доступ 01.12.2026; `src/config.py` |
| Bleed | Для обычной раскраски **no bleed**; весь файл bleed, если нужен хотя бы один bleed-элемент | Bleed не влияет на цену печати, но усложняет компоновку | [KDP Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), доступ 01.12.2026; [KDP Trim/Bleed/Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6), доступ 01.12.2026 |
| Односторонняя печать | Да: рисунок на одной стороне, оборот пустой | KDP paper тонкая (обычно 50–61 lb для white/cream); маркеры проступают | [KDP Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180), доступ 01.12.2026; [Color Lull, 12.11.2026](https://colorlull.com/blog/coloring-books-for-markers/) |

### Толщина линий и сложность по аудитории

Числа ниже — **вендорные рекомендации**, а не официальные стандарты KDP. Их ценность в том, что их можно превратить в проверяемые промпт/QA-ограничения ([Book Illustration AI, 2026](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age)).

| Аудитория | Линия | Объекты/страницу | Белое пространство | Закрытые области | Комментарий |
|---|---:|---:|---:|---|---|
| Дети 2–4 | 5–7 pt | 1–2 | 70–80% | Очень крупные | Никаких мелких деталей |
| Дети 5–8 | 3–5 pt | 3–6 | 55–65% | Крупные | Подходит для crayons/markers |
| Дети 9–12 | 2–3 pt | 6–12 | 40–50% | Средние | Можно чуть больше деталей |
| Взрослые bold & easy | 3–5 px / ~0.75–1.25 mm визуально толстые контуры | 15–30 областей | Много | Средние/крупные | Текущий тренд cozy/bold-easy |
| Взрослые intricate | 1–2 pt | Плотно | 15–30% | Мелкие | Узкая аудитория, сложнее печатать |
| Seniors / large print | 3–5 pt | 2–5 | 55–65% | ≥ ~0.5 in где возможно | Избегать мелких областей и «midnight» страниц |

**Конфликт по DPI/PPI:** KDP требует минимум 300 DPI ([KDP Format Images](https://kdp.amazon.com/en_US/help/topic/G202169030), доступ 01.12.2026), но в notes встречается упоминание 435 PPI на странице KDP Color Ink Options как противоречивое. Консервативная политика: **готовить 300 DPI минимум; 300–600 DPI допустимо, выше 600 DPI не нужно** из-за размера файлов и отсутствия практической пользы ([KDP Manuscript Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950), доступ 01.12.2026).

### Качество, которое влияет на отзывы

Отзывы и возвраты в раскрасках обычно бьют не по «идее», а по физике и линии: промокание, тонкие/серые линии, незамкнутые контуры, размытый low-res, повторяющиеся страницы, слишком сложные страницы для заявленного возраста. Прямых цитат Amazon-отзывов в notes нет (Amazon страницы были недоступны), поэтому это **синтез вендорных/редакционных наблюдений**, а не статистика жалоб ([BookCoversLab, 2026](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI, 2026](https://bookillustrationai.com/blog/how-to-get-kdp-coloring-book-reviews); [ColoringBook.dev, 2026](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi)).

**QA-чеклист перед сборкой PDF:** чистый белый фон; нет серых заливок/градиентов; контуры замкнуты; линия не тоньше целевого порога; нет псевдотекста/артефактов; один стиль на всю книгу; поля не заходят в unsafe-зону; blank backs действительно пустые; обложка читается в thumbnail.

### AI-раскрытие и стиль

KDP требует сообщать об **AI-generated** контенте (текст, изображения, переводы), включая interior/cover artwork, при публикации и при переиздании; AI-assisted инструменты раскрывать не нужно. Существенная ручная правка не снимает обязанность раскрытия, если контент был AI-generated ([KDP Content Guidelines, AI section](https://kdp.amazon.com/en_US/help/topic/G200672390), доступ 01.12.2026). 

Практический вывод: раскрытие — это compliance, а не маркетинг. Покупателя раздражают не «AI» как ярлык, а артефакты: лишние пальцы/предметы, несмыкающиеся линии, псевдотекст, грязные серые, непоследовательный стиль ([The Cooldown, 2024](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/); [The Cooldown, 2024](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/)). Поэтому любой AI-workflow должен заканчиваться ручным/автоматическим QA, а не «сгенерировал — загрузил».

## 5. Листинг, SEO, цена, отзывы и реклама

### Метаданные и поиск

KDP даёт **до 7 backend keyword slots**, 3 категории и контролируемые поля title/subtitle/description/author/contributors. Официальные правила: не использовать вводящие в заблуждение метаданные, не вставлять субъективные утверждения («best», «#1»), не указывать временные claims («new», «on sale»), не использовать чужие бренды/зарегистрированные термины, не дублировать информацию и не писать ключевые слова, не относящиеся к содержимому ([KDP Keywords](https://kdp.amazon.com/en_US/help/topic/G201298500), доступ 01.12.2026; [KDP Metadata Guidelines](https://kdp.amazon.com/en_US/help/topic/G201097560), доступ 01.12.2026).

| Элемент | Хорошая практика | Риск |
|---|---|---|
| Title | Короткое читаемое имя + формат/тема; основное ключевое слово естественно | Keyword stuffing ухудшает CTR и может нарушать правила |
| Subtitle | Аудитория + польза + 1–2 конкретики («Bold & Easy… for Adults and Teens») | Обещания, которых нет внутри книги |
| 7 keywords | Разные углы: тема, стиль, аудитория, повод, смежный интерес; без повторов | Повторы, бренды, «bestseller», нерелевантные слова |
| Categories | 3 релевантные категории; проверять соответствие содержанию | Нерелевантные категории могут быть удалены KDP |
| Description | Первые 2–3 строки продают; буллеты/абзацы о том, что внутри | «100 designs» если их 40 — прямой путь к плохим отзывам |

**Конкретный пример структуры keyword slots (без мусора):** 1) основная тема + coloring book; 2) стиль (bold and easy / large print); 3) аудитория (adults / toddlers ages 2-4); 4) сценарий/benefit (relaxation / screen free); 5) предмет/подтема; 6) подарок/occasion; 7) формат/feature (single sided). Это практический шаблон, не официальное правило KDP; валидировать его нужно через реальный поиск и соответствие правилам ([KDP Keywords](https://kdp.amazon.com/en_US/help/topic/G201298500), доступ 01.12.2026; [Book Illustration AI, 2026](https://bookillustrationai.com/blog/kdp-coloring-book-keywords-7-slots)).

### Цена

| Цена (US, paperback) | Роялти ставка | 100 стр. 8.5×11 B&W, print $2.84 | Комментарий |
|---:|---:|---:|---|
| $7.99 | 50% | $1.16 | Слишком малая маржа после ads/taxes |
| $8.99 | 50% | $1.66 | Всё ещё до 60% порога |
| $9.98 | 50% | $2.15 | Почти у порога, но ставка ещё 50% |
| **$9.99** | **60%** | **$3.15** | **Оптимум по умолчанию** |
| $10.99 | 60% | $3.75 | Можно, если ниша/ценность выдерживают |
| $12.99 | 60% | $4.95 | Для premium/large-print/особого формата |

Консервативно: стартовать с **$9.99**. Поднимать цену имеет смысл только если у книги явная ценность выше рынка (large print, очень толстая, premium positioning) и конверсия не проседает.

### Отзывы и социальное доказательство

KDP прямо говорит, что отзывы могут появляться с задержкой, особенно у low-content/activity/coloring books — **3–4 недели** ([KDP Low-content Books](https://kdp.amazon.com/en_US/help/topic/GGE5T76TWKA85DJM), доступ 01.12.2026). Нельзя платить за отзывы, обменивать скидку/gift card на отзыв или иным образом компенсировать отзывы; разрешены честные ARC/промо-копии без требования положительного отзыва ([KDP Community Guidelines / Customer Reviews](https://kdp.amazon.com/en_US/help/topic/G202101910), доступ 01.12.2026).

Что работает легально: качественный interior (уменьшает негатив), точное описание (уменьшает разочарование), A+ Content с реальными страницами, серия с узнаваемой обложкой, мягкий запрос отзыва в конце книги без стимулов. Ранний «0 отзывов» — нормальное состояние, не повод немедленно резать цену.

### Реклама

Amazon Ads официально доступны для KDP; атрибуция кликов — 14 дней. Детальных официальных бенчмарков CPC/ACOS для раскрасок нет в notes, поэтому любые числа ниже — **сторонняя практика, не норма** ([KDP Advertising](https://kdp.amazon.com/en_US/help/topic/G201499010), доступ 01.12.2026).

| Инструмент | Роль | Консервативный старт | Риск |
|---|---|---|---|
| Amazon Sponsored Products Auto | Сбор поисковых терминов/ASIN | Малый дневной бюджет, 1–2 недели без резких выводов | Слив бюджета на нерелевантные клики |
| Manual keywords | Контроль по проверенным запросам | Только после данных из auto/search term report | Узкий охват |
| Product targeting | Показ рядом с конкурентами | Таргетить похожие, но более слабые книги | Реклама на лидеров со слишком сильным social proof |
| A+ Content | Повышение конверсии | Добавить после live listing | Нельзя цитировать отзывы покупателей как endorsement без правил |

Из-за низкой роялти ($3.15 при $9.99) реклама должна быть очень осторожной. Если CPC $0.70, то одна продажа «стоит» почти четверти роялти до других расходов. Для раскраски логичнее считать **TACoS/общую прибыль**, а не радоваться низкому ACoS на дешёвом ценнике.

## 6. Риски соответствия и качества

| Риск | Почему важен | Как снижать | Источник |
|---|---|---|---|
| Неверный low-content флаг | Раскраски обычно **не** считаются low-content в понимании KDP и требуют обычного обращения; неправильная классификация может ограничить ISBN/серии/фичи | Не отмечать low-content для обычной раскраски; проверять текущую справку | [KDP Low-content Books](https://kdp.amazon.com/en_US/help/topic/GGE5T76TWKA85DJM), доступ 01.12.2026; [CrayonForge, 30.11.2026](https://crayonforge.com/blog/is-a-coloring-book-low-content-on-amazon-kdp/) (вторичный) |
| AI-generated disclosure | Не раскрыть AI-generated images = compliance risk | Отмечать AI-generated при публикации/переиздании, если использовался AI для генерации контента | [KDP Content Guidelines](https://kdp.amazon.com/en_US/help/topic/G200672390), доступ 01.12.2026 |
| IP/торговые марки | Персонажи, бренды, логотипы, фан-арт — быстрый путь к блокировке | Только оригинальные или должным образом лицензированные образы | [KDP Intellectual Property FAQ](https://kdp.amazon.com/en_US/help/topic/G200672400), доступ 01.12.2026 |
| Misleading metadata | Возраст, число страниц, «for kids»/«for adults», keywords | Описание должно точно отражать interior | [KDP Metadata Guidelines](https://kdp.amazon.com/en_US/help/topic/G201097560), доступ 01.12.2026 |
| Качество печати/bleed-through | Бумага KDP тонкая; маркеры проступают | Single-sided, blank backs, предупреждение в описании только если честно; тестовый proof | [KDP Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180), доступ 01.12.2026 |
| Повторы/низкая ценность | «Disappointing content», плохие отзывы, возвраты | Уникальные сцены, QA на дубли, последовательный стиль | [KDP Content Quality](https://kdp.amazon.com/en_US/help/topic/G200952510), доступ 01.12.2026 |
| Сезонный тайминг | Поздний запуск = мёртвый сезонный stock | Загружать за 2–3 месяца до пика | [Midas Christmas, 14.11.2026](https://midastools.co/blog/too-late-christmas-coloring-book-kdp-2026) |

**Отдельный риск KDP Select:** раскраски обычно продаются как paperback; Kindle/ebook формат для раскрасок проблематичен, а KDP Select/free days относятся к eBook. Не строить стратегию раскраски вокруг Select — это несовместимая механика для большинства печатных раскрасок ([KDP eBook Formatting/Quality](https://kdp.amazon.com/en_US/help/topic/G200952510), доступ 01.12.2026; [KDP Select](https://kdp.amazon.com/en_US/help/topic/G200798990), доступ 01.12.2026).

## 7. Пошаговый план запуска под этот репозиторий

Ниже — план, адаптированный к текущему пайплайну репозитория. Он **не требует изменений кода**. Пайплайн уже делает: генерацию prompt scaffold, опциональную генерацию изображений, сборку `output/interior.pdf`, обложки, QA-отчёта и metadata scaffold. Источник правды по командам — `kdp.py --help` и `AGENTS.md`.

### Шаг 0. Зафиксировать продуктовую спецификацию в `books/<name>/book.yaml`

Создайте папку книги `books/<name>/` с `book.yaml` и пустыми `input/`, `prompts/` (создадутся командами). Для рекомендуемого старта выставьте:

```yaml
title: "Cozy Bakery Coloring Book"
description: "Cozy bakery scenes for adults and teens: storefronts, pastries, coffee, bakers, cats, rainy windows."

trim_size:
  width_in: 8.5
  height_in: 11

dpi: 300
page_count:
  min: 100
  max: 100

background: white
color_mode: grayscale
image_fit: contain
safe_margin_in: 0.25
extra_safe_margin_in: 0.05
cover_bleed_in: 0.125

consistency:
  character_style: "same warm, cute, rounded cozy illustration style throughout"
  line_style: "consistent bold smooth outlines on every page"
  complexity: "low to medium — bold and easy, large open areas"
  target_age: "adults and teens"
  aspect_ratio: ""

generate:
  provider: recraft   # или firefly, если настроен

kdp:
  paper_type: white
  subtitle: "Bold & Easy Relaxing Scenes of Cakes, Bread, Coffee, and Sweet Treats for Adults and Teens"
  is_adult_content: false
  low_content_book: false
  large_print: false
```

**Почему именно так:** `page_count.min == max == 100` даёт 50 односторонних дизайнов + 50 blank backs (или иную схему, но счёт страниц должен быть осознанным) и удерживает книгу в flat print зоне 24–110. `8.5x11`, `300 DPI`, `white`, `grayscale` соответствуют дефолтам репозитория и KDP-практике. Не меняйте trim/DPI после публикации без нового издания; KDP trim size нельзя изменить на опубликованной книге ([KDP Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950), доступ 01.12.2026).

### Шаг 1. Сгенерировать scaffold промптов

```bash
python kdp.py prompts books/<name>
```

Команда создаёт `books/<name>/prompts/*.md` по `book.yaml` (`title/description/style/consistency/page_count.max`). Это scaffold: нужно заполнить `[SUBJECT]` в каждом файле конкретной сценой, сохраняя единый стиль и не повторяя сцены.

**Проверка качества промптов:** каждая сцена уникальна; нет брендов/IP; нет текста/букв/watermark внутри изображения; стиль bold & easy; большие закрытые области; чистый белый фон. Это вручную контролирует агент/автор по skill `skills/generate-page-prompts.md`.

### Шаг 2. Получить изображения

Вариант A — внешний генератор: положить готовые PNG/JPG в `books/<name>/input/` в нужном порядке/именах.  
Вариант B — встроенная команда:

```bash
python kdp.py generate books/<name>
```

Провайдер берётся из `book.yaml -> generate.provider` (`recraft` или `firefly`), как описано в `AGENTS.md`. Команда загружает результаты в `input/`. Для переделки конкретных плохих страниц:

```bash
python kdp.py regenerate books/<name> 025 031 cover
```

**Важно:** `build/validate/status/clean` не меняют `input/`; `generate/regenerate` — единственные команды, которые пишут туда по замыслу пайплайна (`AGENTS.md`).

### Шаг 3. Собрать interior и QA

```bash
python kdp.py build books/<name>
```

Команда запускает полный пайплайн: чтение `input/`, обработка страниц в `work/`, сборка `output/interior.pdf`, `output/cover.pdf` (wrap), `output/cover_front.pdf`, `output/cover.png`, `output/manifest.json`, QA `qa/report.json` и `qa/report.html`. 

**Критерий выхода:** exit code `0` и статус PASS или WARNING. WARNING — PDF создан, но нужно открыть `qa/report.html` перед загрузкой. Exit code `1` = FAILED: не загружать в KDP.

Промежуточные проверки:

```bash
python kdp.py status books/<name>
python kdp.py validate books/<name>
```

`validate` не пересобирает output; `status` показывает конфиг и последний QA summary. Перед финалом проверьте: число страниц = 100, нет дубликатов, нет почти пустых страниц, cover читается, поля в норме.

### Шаг 4. Подготовить KDP metadata crib sheet

```bash
python kdp.py metadata books/<name>
```

Команда создаёт `books/<name>/metadata.md` из `book.yaml -> kdp`. Затем заполните поля, которые нельзя угадывать: author/contributor имена, copyright/public domain, adult content, категории, keywords, description, pricing. Репозиторий специально предупреждает: **не изобретать автора и copyright-статус** (`skills/generate-kdp-metadata.md` / AGENTS).

**Порядок важен:** metadata лучше финализировать **после** clean build, иначе описание может обещать 50 designs при 42 готовых. `status`/QA могут подсветить расхождения.

### Шаг 5. Ручная загрузка в KDP

Пайплайн не загружает в Amazon. Загрузите вручную: `output/interior.pdf` как manuscript, `output/cover.pdf` как full wrap cover (или используйте KDP Cover Creator, если осознанно выбрали). В форме KDP проверьте: paperback, ч/б interior, white paper, trim 8.5×11, bleed settings как в файле, цена $9.99, 3 категории, 7 keywords, описание, AI-generated disclosure если применимо. Закажите proof/preview до публикации.

### Шаг 6. После публикации

Не паникуйте из-за отсутствия отзывов первые 3–4 недели. Проверьте индексирование по ключевым словам, конверсию, Ads search terms, качество preview. Если страница слабая по QA/отзывам — исправляйте контент и переиздавайте осторожно; помните, что AI-generated disclosure нужен и при перепубликации.

## 8. Что остаётся неопределённым

| Область | Что неизвестно/слабо | Как действовать консервативно |
|---|---|---|
| Реальные продажи по BSR | Amazon не раскрывает sales; сторонние калькуляторы дают ±30% и более | Использовать BSR только для относительного сравнения и порядка величины ([KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140), доступ 01.12.2026; [KDPTop, 20.11.2026](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/)). |
| Конверсия листингов | Нет надёжного публичного бенчмарка CVR для раскрасок | Не закладывать в бизнес-план агрессивную конверсию; тестировать через Ads/A+ и собственные данные. |
| CPC/ACoS/TACoS для раскрасок | Официальных бенчмарков нет; сторонние числа общие по книгам | Стартовать с малого бюджета, считать TACoS от роялти, не масштабировать без данных ([KDP Advertising](https://kdp.amazon.com/en_US/help/topic/G201499010), доступ 01.12.2026). |
| «Идеальное» число страниц | Adult cozy тяготеет к 40 designs, детские indie — к ~100+ стр. | Использовать 100 стр. как дефолт; A/B тестировать в рамках серии, не меняя цену хаотично. |
| Долгосрочная устойчивость cozy-тренда | Текущий пик 2024–2026 может нормализоваться | Строить серию вокруг evergreen-аудитории, а не одного визуального тренда. |
| Эффект «hand-drawn / not AI» | Нет твёрдых данных о конверсии | Не обещать то, что нельзя доказать; фокус на качестве линий и оригинальности. |
| Категорийные рекомендации | Amazon меняет browse nodes/опыт категорий; старые «добавьте 10 категорий через support» советы устарели | Использовать текущие KDP rules: до 3 категорий, релевантность, проверка после 72 ч ([KDP Categories](https://kdp.amazon.com/en_US/help/topic/G200652170), доступ 01.12.2026). |
| Формат 8.5×8.5 vs 8.5×11 | Оба сильны, но в разных сегментах | Выбирать по аудитории: adult cozy/gift — можно 8.5×8.5; kids/large print — 8.5×11. |

## 9. Источники

### Официальные источники KDP/Amazon

- [KDP Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340) — тарифы печати, fixed/per-page, large/regular trim. Доступ 01.12.2026.
- [KDP Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330) — ставки роялти 50/60%, порог $9.99 для US. Доступ 01.12.2026.
- [KDP Print Options / Trim Size](https://kdp.amazon.com/en_US/help/topic/G201834180) — trim sizes, paper/ink, bleed basics. Доступ 01.12.2026.
- [KDP Trim, Bleed, and Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) — размеры bleed, поля, gutter. Доступ 01.12.2026.
- [KDP Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950) — PDF, DPI, bleed, spine/margin/gutter rules. Доступ 01.12.2026.
- [KDP Format Images in Your Book](https://kdp.amazon.com/en_US/help/topic/G202169030) — 300 DPI, вставка изображений. Доступ 01.12.2026.
- [KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140) — что означает BSR и чего он не означает. Доступ 01.12.2026.
- [KDP Timelines](https://kdp.amazon.com/en_US/help/topic/G202173620) — задержки обновления рангов/изменений. Доступ 01.12.2026.
- [KDP Metadata Guidelines](https://kdp.amazon.com/en_US/help/topic/G201097560) — title/subtitle/keywords/metadata rules. Доступ 01.12.2026.
- [KDP Keywords](https://kdp.amazon.com/en_US/help/topic/G201298500) — 7 keyword slots, запреты. Доступ 01.12.2026.
- [KDP Categories](https://kdp.amazon.com/en_US/help/topic/G200652170) — 3 категории, 72 часа, релевантность. Доступ 01.12.2026.
- [KDP Low-content Books](https://kdp.amazon.com/en_US/help/topic/GGE5T76TWKA85DJM) — определение low-content, задержка отзывов 3–4 недели для activity/coloring. Доступ 01.12.2026.
- [KDP Content Guidelines / AI](https://kdp.amazon.com/en_US/help/topic/G200672390) — AI-generated disclosure, IP, misleading content. Доступ 01.12.2026.
- [KDP Content Quality](https://kdp.amazon.com/en_US/help/topic/G200952510) — disappointing content, Kindle suitability. Доступ 01.12.2026.
- [KDP Intellectual Property FAQ](https://kdp.amazon.com/en_US/help/topic/G200672400) — права, бренды, public domain proof. Доступ 01.12.2026.
- [KDP Advertising for KDP Books](https://kdp.amazon.com/en_US/help/topic/G201499010) — Sponsored Products/Brands, атрибуция. Доступ 01.12.2026.
- [KDP A+ Content](https://kdp.amazon.com/en_US/help/topic/GHL7P99B7AA543CN) — модули, запреты на цитаты отзывов. Доступ 01.12.2026.
- [KDP Start a Book Series](https://kdp.amazon.com/en_US/help/topic/GMFKBUS43QQ5AJ5A) — eligibility, low-content exclusion. Доступ 01.12.2026.
- [KDP Select](https://kdp.amazon.com/en_US/help/topic/G200798990) — eBook/KU программа, не paperback promo. Доступ 01.12.2026.
- [KDP Customer Reviews](https://kdp.amazon.com/en_US/help/topic/G202101910) — правила отзывов, compensated reviews. Доступ 01.12.2026.
- [KDP Cover Creator / Spine Text](https://kdp.amazon.com/en_US/help/topic/G201953020) — обложка, корешок. Доступ 01.12.2026.

### Рыночные снимки и модельные оценки

- [CrayonForge: Best Selling Coloring Books on Amazon](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) — снимок 06.11.2026, метод SerpApi, CSV. Опубликовано 11.11.2026.
- [CrayonForge CSV 06.11.2026](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/amazon-coloring-bestsellers-2026-11-06.csv) — первичные поля снимка. 06.11.2026.
- [Midas Tools: Is the KDP Coloring Book Market Saturated?](https://midastools.co/blog/kdp-coloring-book-market-saturated-2026) — срез top-100 grown-ups. 30.10.2026.
- [Midas Tools: 26 Coloring Book Niches](https://midastools.co/blog/best-coloring-book-niches-kdp-2026) — нишевой срез, BSR/reviews/newcomers. 04.11.2026.
- [Midas Tools: Best-Selling Kids Coloring Books](https://midastools.co/blog/best-selling-kids-coloring-books-amazon-2026) — детский top-100. 08.11.2026.
- [Midas Tools: Hot New Releases](https://midastools.co/blog/amazon-coloring-book-new-releases-2026) — новинки. 16.11.2026.
- [Midas Tools: Too Late for Christmas Coloring Book](https://midastools.co/blog/too-late-christmas-coloring-book-kdp-2026) — сезонный тайминг. 31.10.2026/14.11.2026.
- [KDPTop: Painting Category](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/) — модельная оценка, ±30%. 20.11.2026, обновлено 29.11.2026.
- [KDPTop: Religious & Inspirational](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/) — модельная оценка. 15.11.2026.
- [KDPTop: Arts Breakouts Week](https://kdptop.com/blog/arts-music-photography-breakouts-week/) — новинки/оборачиваемость. 31.10.2026.
- [KDPTop: Keyword Christmas Coloring Book](https://kdptop.com/research/keywords/christmas-coloring-book/) — оценка search volume/conversion. 29.11.2026.
- [Publishers Weekly: Hot Activity Book Sector](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101056-hot-activity-book-sector-offers-screen-free-fun.html) — Circana BookScan, 16.7M, Coco Wyo ~25%. 14.08.2026.
- [Publishers Weekly: Print Sales 2025](https://www.publishersweekly.com/pw/by-topic/industry-news/financial-reporting/article/99417-print-book-sales-rose-slightly-in-2025.html) — рынок печатных книг США 2025. 09.01.2026.
- [KWS Trends: Coloring Book US](https://www.kwstrends.com/keywords/us/coloring-book) — Semrush/Google trends оценка. 13.11.2026.

### Формат, производство, качество

- [JMC Colors: Amazon Coloring Book Trends June 2025](https://jmccolors.com/blogs/coloring-book-guides/amazon-coloring-book-trends-june-2025) — 40 designs, 8.5×8.5 share. June 2025.
- [InkChamps: 500 Coloring Books Analyzed](https://inkchamps.com/blog/500-coloring-books-analyzed-top-kdp-niches-2026) — 40–60 pages, reviews/dollar. May 2026.
- [Book Illustration AI: How Many Pages](https://bookillustrationai.com/blog/how-many-pages-should-a-kdp-coloring-book-have) — page-count/print math. Apr 2026.
- [Book Illustration AI: Line Weight by Age](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age) — вендорные рекомендации по линиям. 2026.
- [Book Illustration AI: AI Prompt Mistakes](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books) — артефакты/QA. 2026.
- [BookCoversLab: KDP Coloring Book Requirements](https://bookcoverslab.com/blog/kdp-coloring-book-requirements) — сводка требований (вендор). 2026.
- [ColoringBook.dev: Fix Fuzzy AI Line Art](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi) — очистка линий. 2026.
- [Color Lull: Coloring Books for Markers](https://colorlull.com/blog/coloring-books-for-markers/) — bleed-through/single-sided. 12.11.2026.
- [BookPrint Tools Calculator](https://bookprinttools.com/calculators/book-printing-cost-calculator/) — сверка расхождения на 110 стр. Доступ 01.12.2026.

### Листинг, реклама, риски

- [Kindlepreneur: Amazon Ads for Authors](https://kindlepreneur.com/amazon-ads-for-authors/) — сторонний Ads blueprint, не специфичен для раскрасок. Обновлено 27.03.2026.
- [Book Illustration AI: KDP Coloring Book Keywords 7 Slots](https://bookillustrationai.com/blog/kdp-coloring-book-keywords-7-slots) — практический framework. 2026.
- [KDP Coloring Book Studio: Holiday Launch Calendar](https://kdpcoloringbook.com/en/blog/holiday-coloring-book-kdp-timing-plan-a-seasonal-launch-calendar) — тайминг сезонных книг. 18.10.2026.
- [The Cooldown: AI Coloring Book Reddit](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/) — пользовательские жалобы на AI-артефакты. 2024.
- [The Cooldown: AI Coloring Book Boundaries](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/) — жалобы на незамкнутые контуры. 2024.
- [Book Riot: Bold and Cozy Coloring](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies) — Coco Wyo, тренд, споры. 19.12.2024.
- [The Conversation: Adult Colouring Books Are Bestsellers Again](https://theconversation.com/adult-colouring-books-are-bestsellers-again-it-makes-sense-in-our-anxious-age-275216) — контекст тренда. 09.02.2026.
- [KDP Quick Scout: BSR Sales Estimates Accuracy](https://www.kdpquickscout.com/blog/kdp-sales-estimates-accuracy/) — ограничения BSR→sales. 09.10.2026.
- [PublishFlow: Why BSR Sales Estimates Are Wrong](https://publishflow.ai/knowledge-hub/blog/why-bsr-sales-estimates-are-wrong/) — snapshot vs month. 31.10.2026.
