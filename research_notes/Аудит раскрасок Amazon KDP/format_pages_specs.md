# Физические спецификации и формат раскраски Amazon KDP (US, состояние на декабрь 2026)

> Метод: приоритет — официальные help-страницы KDP (прочитаны напрямую в декабре 2026; на страницах указаны «Total KDP Select Author Earnings October 2026», т.е. контент актуален). Практика продавцов/читателей помечена отдельно и не смешивается с требованиями KDP. Арифметика, помеченная «расчёт», выводится из официальных формул KDP, а не приводится как цитата.

## 1. Официальные требования KDP: trim size и число страниц

### Takeaway
Для раскраски US-рынка базовый формат — 8.5″ × 11″ (21.59 × 27.94 см), но это **large trim size** (дороже по странице, чем 6×9). Минимум KDP — 24 страницы; максимум для 8.5×11 — 590 (white/premium color), 550 (cream), 578 (groundwood), 600 (standard color). Число страниц KDP округляет до чётного вверх.

### Cited Findings
**Официальное требование — размеры и лимиты (kdp.amazon.com):**
- Список trims KDP (paperback): 5×8, 5.06×7.81, 5.25×8, 5.5×8.5, 6×9, 6.14×9.21, 6.69×9.61, 7×10, 7.44×9.69, 7.5×9.25, 8×10, 8.25×6, 8.25×8.25, 8.5×8.5, 8.5×11, 8.27×11.69 (A4). «Большим» считается trim >6.12″ в ширину **или** >9″ в высоту — сюда попадают 8×10, 8.25×8.25, 8.5×8.5 и 8.5×11 — [KDP: Set Trim Size, Bleed, and Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6); [KDP: Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- Для 8.5×11: black+white → 24–590; cream → 24–550; groundwood → 24–578; standard color → 72–600; premium color → 24–590. Для 6×9 и 8×10: 24–828 (white), 24–776 (cream), 24–812 (groundwood), 72–600 (standard), 24–828 (premium). Для 8.25×8.25: 24–800 / 24–750 / 24–784 / 72–600 / 24–800 — [KDP: Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950).
- Custom trim разрешён только в диапазоне ширина 4″–8.5″, высота 6″–11.69″ — [KDP: Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- «We'll calculate your page count based on your manuscript file, rounding up to an even number if necessary. The minimum page count is 24 pages»; каждая страница имеет лицевую и оборотную сторону = 2 страницы — [KDP: Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950); [KDP: Fix Paperback and Hardcover Formatting Issues](https://kdp.amazon.com/en_US/help/topic/G201834260).
- После публикации trim size изменить нельзя (требуется новое издание/книга) — практический вывод из [KDPEasy: Trim Sizes](https://www.kdpeasy.com/trim-sizes) («Trim can't change after you publish… choose before your first upload», прочитано 8 ноября 2026).

**Практика/рынок:**
- Реальный пример 2026 года: Amazon-листинг «Alcohol Markers Coloring Book» (Independently published, 8 сентября 2026): 8.5″ × 11″, **125 страниц**, «30+ unique coloring pages», single-sided, 3 чёрных страницы-подложки, мягкая глянцевая обложка, цены в блоке рекомендуемых $9.99–$12.37 — [Amazon: B0HJ6V2LY7](https://www.amazon.com/Alcohol-Markers-Coloring-Book-Bleed-Through/dp/B0HJ6V2LY7).

### Inferences
- 8.5×11 даёт максимальную площадь рисунка и «ожидаемый» размер раскраски, но переводит книгу в класс large trim: при прочих равных страница дороже на $0.005 (B&W) и на $0.0147 (standard color) [расчёт по [KDP: Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340)].
- Если сделать 50 односторонних рисунков + титул/ Контент, получится ~104–110 страниц — как раз верхняя граница «плоской» платы за печать (см. §2). 60 рисунков = ~120+ страниц → выход за порог.

### Gaps
- Надёжной выборки «топ-100 продаваемых раскрасок → медианное число страниц» в открытых источниках не найдено; доступен лишь отдельный листинг и косвенные упоминания. Не следует утверждать, что «100 страниц — оптимум продаж» как факт.
- Нет официальных данных KDP о влиянии числа страниц на конверсию/рейтинг; есть только стоимостная математика.

## 2. Бумага, краска и точная стоимость печати (пороги и примеры)

### Takeaway
Главный стоимостной порог US: **до 110 страниц включительно** B&W-large стоит фиксированные **$2.84** ( regular — $2.30), дальше — **$1.00 + $0.017/страницу** (regular — $1.00 + $0.012).Поэтому 60- и 100-страничные 8.5×11 B&W-книги стоят одинаково. Цветная печать в разы дороже; standard color недоступен ниже 72 страниц.

### Cited Findings
**Официальное требование — типы бумаги/краски ([Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180), [Color Ink Options](https://kdp.amazon.com/en_US/help/topic/GX56BFPW4BKNPGFW), [Groundwood Paper](https://kdp.amazon.com/en_US/help/topic/G99WKT9FARBGHBJF)):**
- B&W: cream или white **50–61 lb (74–90 GSM)**; groundwood **45 lb (60 GSM)**. Color: standard — white 50–61 lb (74–90 GSM), premium — white 60–71 lb (88–105 GSM). Вес варьируется в зависимости от типаографии.
- Обложка paperback печатается на **80 lb (220 GSM) white stock**, финиш **glossy или matte**; glossy типичен для детских/нехудожественных книг, matte — для художественных.
- Groundwood: более высокая непрозрачность и «тёплая» текстура, но **не рекомендуется для страниц с большим количеством краски** — чернила могут просвечивать; KDP оставляет за собой право заменить бумагу на cream/white. Стоимость на ~5% ниже за страницу.
- Color Ink Options: standard print — струйная печать на более лёгкой бумаге, матовый вид, меньшая резкость/насыщенность; premium — тонерная, для.image-heavy книг. Книга 120 страниц: standard regular **$4.06**, premium regular **$8.80**, standard large **$5.824**, premium large **$10.60** — [KDP: Color Ink Options](https://kdp.amazon.com/en_US/help/topic/GX56BFPW4BKNPGFW).
- Выбор краски/бумаги блокируется после публикации (ISBN), можно менять только paper type внутри B&W (cream↔white↔groundwood) — [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- Bleed и финиш обложки **не влияют** на стоимость печати — [KDP: Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340).

**Официальная формула и тарифы Amazon.com ([KDP: Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340)):**
`Printing cost = Fixed cost + (page count × per-page cost)`.

| Конфигурация | Диапазон | Regular trim | Large trim (вкл. 8.5×11) |
|---|---|---|---|
| B&W white/cream | 24–110 стр. | $2.30 фикс., $0/стр. | **$2.84 фикс., $0/стр.** |
| B&W white/cream | 111–828 стр. | $1.00 + $0.012/стр. | **$1.00 + $0.017/стр.** |
| Groundwood | 24–112 / 114–828 | $2.23 / $1.00 + $0.0114 | $2.75 / $1.00 + $0.0162 |
| Premium color | 24–40 / 42–828 | $3.60 / $1.00 + $0.065 | $4.20 / $1.00 + $0.080 |
| Standard color | 72–600 | $1.00 + $0.0255 | **$1.00 + $0.0402** |

**Роялти ([KDP: Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330)):** `(royalty rate × list price) − printing costs`. На Amazon.com: **50% при цене ≤$9.98; 60% при ≥$9.99**. Expanded Distribution: 40% минус печать. Минимальная цена = printing cost / ставка роялти; максимум на Amazon.com $250.

### Inferences — точные расчёты (все по формулам выше)
- **B&W, large trim 8.5×11:** 60 стр. = $2.84; 100 стр. = $2.84; 110 стр. = $2.84; 111 стр. = $2.887; 120 стр. = **$3.04**; 150 стр. = $3.55; 200 стр. = $4.40; 300 стр. = $6.10. (Официально подтверждённый аналог: 300-стр. regular = $4.60 — [Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340).)
- **Точка перегиба:** 110→111 страниц — фиксированная плата сменяется постраничной:  разница всего **+$0.032** на 111-й странице; дальше каждая страница добавляет $0.017 (large) / $0.012 (regular). Психологический «бесплатный» диапазон — 24–110 страниц.
- **Regular trim 6×9 дешевле large на тех же 120 страницах:** $2.44 против $3.04 (разница $0.60/копию); на 300 страницах $4.60 против $6.10 ($1.50/копию).
- **Рабочие примеры 60 и 100 страниц, 8.5×11, B&W white, Amazon.com:**
  - Цена $6.99 (ставка 50%): $3.495 − $2.84 = **$0.655 ≈ $0.66 роялти** — и для 60, и для 100 страниц.
  - Цена $7.99: $3.995 − $2.84 = **$1.155 ≈ $1.16**; цена $8.99 → **$1.655 ≈ $1.66**; цена $9.98 → **$2.15**.
  - Цена $9.99 (ставка 60%): $5.994 − $2.84 = **$3.154 ≈ $3.15** — и для 60, и для 100 страниц. Переход с $9.98 на $9.99 даёт +$1.00 за счёт ставки; суммарный скачок роялти ≈ **+$1.00** (с $2.15 до $3.15).
  - Expanded Distribution при $9.99: $3.996 − $2.84 = **$1.156 ≈ $1.16**.
  - Для сравнения 120 стр. при $9.99: $5.994 − $3.04 = **$2.95**; при $6.99: $0.46.
  - Минимальная цена при 50%-ставке: $2.84 / 0.50 = **$5.68** (расчёт по [Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340)); формально $2.84/0.60 = $4.73, но 60%-ставка применяется только от $9.99, поэтому на практике минимум ниже $9.99 считается по 50%.
- **Цвет для 8.5×11 (large):** premium 100 стр. = $1 + 100×$0.08 = **$9.00**; standard 100 стр. = $1 + 100×$0.0402 = **$5.02**; B&W = $2.84. Standard color при 60 страницах недоступен (минимум 72). Отношение premium/B&W ≈ 3.2×.
- **Вывод о цене:** при $6.99 и 60–110 страницах маржа мизерная ($0.66); порог $9.99 критичен. Типичные листинги в блоке рекомендаций Amazon — $9.99/$11.69/$12.37 [Amazon: B0HJ6V2LY7](https://www.amazon.com/Alcohol-Markers-Coloring-Book-Bleed-Through/dp/B0HJ6V2LY7).

### Gaps
- Официальная страница [Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330) утверждает, что «trim size … don't affect printing cost», что **противоречит** [Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), где large/regular различаются. Надёжнее пользоваться таблицей Printing Cost (она детальнее и подтверждена примером Color Ink Options).
- Точные цифры себестоимости зависят от рынка и меняются KDP; перепроверять калькулятором перед публикацией — [Printing Cost & Royalty Calculator](https://kdp.amazon.com/en_US/help/topic/GSQF43YAMUPFTMSP). Калькулятор не учитывает Expanded Distribution.

## 3. Односторонняя или двусторонняя печать; прокладка/прозрачность бумаги

### Takeaway
KDP **не имеет опции «только односторонняя печать»** — односторонность достигается содержимым файла: рисунок на нечётных страницах, чистый оборот. Это community-стандарт раскрасок из-за маркеров; KDP предлагает только 50–61 lb white/cream, groundwood 45 lb — тонкую бумагу, так что «толстой бумаги» в KDP нет.

### Cited Findings
**Официальное:**
- KDP задаёт только комбинации ink+paper и не даёт опции «single-sided printing» как опцию печати; число страниц считается по файлу, чётная/нечётная нумерация регламентирована — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950). Односторонний макет — решение автора (пустые оборотные страницы).
- Слишком много пустых страниц — причина отклонения: «Manuscripts with missing pages, or excessive blank pages will be rejected» — [Create a Paperback Cover / Pre-publication checklist](https://kdp.amazon.com/en_US/help/topic/G201953020); [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950). Важно: для раскраски пустые обороты — **осмысленный дизайн**, но KDP-чекер может счесть их «excessive blank pages»; в Prints Previewer such pages нужно проверить.
- Groundwood (самая «плотная на ощупь») всё равно 45 lb (60 GSM) и **не подходит для тяжелого ink coverage** — [Groundwood Paper](https://kdp.amazon.com/en_US/help/topic/G99WKT9FARBGHBJF); [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- Рекомендация KDP для серого фона: минимальная заливка 10% grayscale; минимальная толщина линий 0.75 pt / 0.01″ — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950). Это важно для тонких контуров раскраски.

**Community/рыночная практика:**
- Гид 12 ноября 2026: «Single-sided pages matter more than anything else: bleed-through then lands on a blank back, not on another design. Always slip a blotter sheet behind the page… Alcohol markers bleed through almost any book paper» — [Color Lull: Coloring Books for Markers](https://colorlull.com/blog/coloring-books-for-markers/).
- Там же различение bleed-through / ghosting / feathering и совет: water-based markers и гелевые ручки могут работать и на двусторонних книгах, но alcohol-маркеры почти всегда проступают — [Color Lull](https://colorlull.com/blog/coloring-books-for-markers/).
- «Art markers will bleed through but we always recommend putting a piece of copy paper behind the image»; Creative Haven — пример односторонних книг с не самой толстой бумагой — [Coloring Book Addict: One sided coloring books](https://coloringbookaddict.com/one-sided-coloring-books-adults/).
- «Single-sided books are easiest for markers. If a book is double-sided and you care about both illustrations, colored pencils are the lower-risk choice» — [The Coloring Book Hub](https://thecoloringbookhub.com/learn/prevent-marker-bleed-through).
- Реальный листинг: 125 страниц, «illustrations are single-sided with 3 black backing pages to prevent bleed-through» — [Amazon: B0HJ6V2LY7](https://www.amazon.com/Alcohol-Markers-Coloring-Book-Bleed-Through/dp/B0HJ6V2LY7).

### Inferences
- Оптимальная KDP-конструкция для раскраски: 1 рисунок на правой (нечётной) странице, левая (чётная) — чистая; это даёт N рисунков ≈ (страницы − титульные)/2. На 100–110 страниц помещается ~48–52 рисунка без выхода за порог $2.84.
- White paper обычно предпочтительнее cream для контраста чёрного контура; cream мягче и меньше утомляет глаза при длинных сессиях — это практика, а не требование KDP; official fact лишь в том, что color ink печатается только на white, «which shows a higher contrast for images and graphics» [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- Книга с «чёрными подложками» (black backing) увеличивает ink coverage и может ухудшить show-through на 50–61 lb; пример с 3 чёрными страницами есть, но это единичный листинг, не доказательствовысокого качества.

### Gaps
- Нет публикуемых KDP-тестов «прозрачность 50 lb vs 61 lb при маркерах»; вес зависит от типографии, поэтому гарантии отсутствия проступления дать нельзя.
- Не найдено систематизированной выборки отзывов покупателей с жалобами на bleed-through с указаниемчислом страниц и бумагой; качественные источники выше — блоги и один листинг.

## 4. Файл интерьера: DPI, пиксели, bleed, поля, формат, отказы

### Takeaway
Интерьер без bleed = точный trim size; с bleed = trim + 0.125″ по ширине и +0.25″ по высоте. Поля: минимум 0.25″ (без bleed) / 0.375″ (с bleed) + gutter по числу страниц. Все изображения ≥300 DPI, файл ≤650 MB, layers/transparency сплющиваются, шрифты встраиваются.

### Cited Findings
**Официальное требование:**
- «All images (both cover and manuscript) should be at least 300 DPI»; максимум ≥600 DPI не рекомендуется из-за таймаутов, лимит файла **650 MB** — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950).
- Изображения вставляются в исходном размере, 100%, one layer, ≥300 DPI; «low resolution» = <200 DPI; ручная подстановка DPI не повышает качество — [KDP: Format Images in Your Book](https://kdp.amazon.com/en_US/help/topic/G202169030).
- Противоречие в официальных страницах: [Color Ink Options](https://kdp.amazon.com/en_US/help/topic/GX56BFPW4BKNPGFW) указывает «Pixel per inch 435» дляstandard/premium color, тогда как [Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950) и [Format Images](https://kdp.amazon.com/en_US/help/topic/G202169030) требуют минимум 300 DPI. Безопасный ориентир — 300 DPI минимум, sizable запас.
- Bleed: обрезка забирает 0.125″ (3.2 мм) сверху, снизу и снаружи; объект должен выходить за линию реза на 0.125″. Для интерьера формула: высота = trim height + 0.125×2; ширина = trim width + 0.125. Примеры: 6×9 → 6.125×9.25; 8.5×11 → **8.625×11.25**; 8.25×8.25 → 8.375×8.5; 8×10 → 8.125×10.25 — [Set Trim Size, Bleed, and Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6).
- «Even if just one page in your interior requires bleed, then your entire file should be set up with bleed»; bleed поддерживается только для fixed-format файлов (PDF) — [там же](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6).
- Поля: top/bottom/outside min **0.25″** без bleed и **0.375″** с bleed; gutter: 24–150 стр. 0.375″; 151–300 — 0.5″; 301–500 — 0.625″; 501–700 — 0.75″; 701–828 — 0.875″ — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950); [Set Trim Size, Bleed, and Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6).
- Manuscript: PDF обязателен при bleed; без bleed допустимы PDF, DOC, DOCX, RTF, HTML, TXT. Развороты (2-up) запрещены — только постраничные файлы — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950).
- Типичные причины отказа (официальный список): несплющенные прозрачность/слои, заблокированные файлы, emoji в именах, crop/trim marks, закладки, комментарии, невидимые объекты, аннотации, placeholder text, metadata,пропущенные страницы, чрезмерно пустые страницы, отсутствие title на обложке, отсутствие barcode, неверная пагинация, логотипы/водяные знаки PDF-создателя — [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950).
- Print Previewer: автоматическая проверка (errors блокируют, warnings не блокируют) + ручная проверка после отправки; проверяет margins, cover size, fonts; sometimes масштабирует/рефлоуит текст — [Fix Paperback and Hardcover Formatting Issues](https://kdp.amazon.com/en_US/help/topic/G201834260).
- Conversion errors: шрифты не встроены, повреждённые/не embed изображения, [OBJ]/[LSEP], нелатиница — [Understanding Conversion Errors](https://kdp.amazon.com/en_US/help/topic/GBBFDQYBCX39PHLA).

**Inferences — точные пиксели при 300 DPI (расчёт из trim/bleed и требования 300 DPI):**
| trim | без bleed, px | с bleed, px |
|---|---|---|
| 8.5×11 | **2550 × 3300** | **2587.5 × 3375** → округляем 2588 × 3375 |
| 6×9 | 1800 × 2700 | 1837.5 × 2775 |
| 8×10 | 2400 × 3000 | 2437.5 × 3075 |
| 8.25×8.25 | 2475 × 2475 | 2512.5 × 2550 |
| 5×8 | 1500 × 2400 | 1537.5 × 2475 |

### Inferences
- Для раскраски с контуром до самого края нужен bleed всего файла; если рамка/контур отступает ≥0.375″, проще и дешевле (по риску) делать no-bleed и PDF ровно 8.5×11 = 2550×3300 px.
- Gutter 0.375″ при ≤150 стр. и 0.25″ внешние — при одностороннем рисунке «внутренняя» сторона также должна соблюдать gutter (зеркальные поля в Word).

### Gaps
- KDP не публикует список «PDF/X-1a obligatory»; требование — именно PDF с заданными размерами/полями, встроенными шрифтами и сплющенной графикой. Не найдено официального подтверждения, что PDF/X обязателен.
- Нет свежей выборки KDP Community с реальными скриншотами ошибок: движок форума не отдал страницы поисковикам во время исследования;использованный официальный список причин отказов покрывает вопрос.

## 5. Обложка: PDF, блейд, корешок, текст на корешке, barcode, finish

### Takeaway
Обложка — **один PDF** со спинкой, задней и передней сторонами; bleed 0.125″ со всех сторон обязателен. Ширина корешка считается по формулам KDP; текст на корешке — только от 80 страниц (консервативно). Штрихкод либо ваш (2″×1.2″), либо ставится KDP в правый нижний угол — зона должна быть пустой.

### Cited Findings
**Официальное требование ([Create a Paperback Cover](https://kdp.amazon.com/en_US/help/topic/G201953020), [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950), [Barcodes](https://kdp.amazon.com/en_US/help/topic/G5HDYGP4BXLX4RUW)):**
- Формат: single PDF, back+spine+front одним изображением; ≤650 MB, рекомендуется ≤40 MB. Размер: `Cover Width = Bleed + Back Width + Spine Width + Front Width + Bleed`; `Cover Height = Bleed + Trim Height + Bleed`; bleed = 0.125″ (3.2 мм) на всех сторонах; нижний bleed не может превышать 0.125″.
- Контент не для обреза — минимум 0.25″ (6.4 мм) от внешнего края; текст лица/спинки — минимум 0.125″ внутри trim lines; границы/бордюры не рекомендуются, при наличии — ≥0.25″ внутрь от линии реза; допускается сдвиг корешка ±0.0125″ (3.2 мм).
- Ширина корешка: white = страницы × **0.002252″** (0.0572 мм); cream = × **0.0025″** (0.0635 мм); groundwood = × 0.00235″; color = × 0.002347″ (standard color в другой = ×0.002252″).
- Текст на корешке: KDP print только на книгах «>79 pages»; [Create a Paperback Cover](https://kdp.amazon.com/en_US/help/topic/G201953020) также говорит «at least 79 pages», а для Cover Creator/Cover Studio — минимум **80**; зазор ≥0.0625″ (1.6 мм) по бокам, запас на "...variance" 0.0625″. Конфликт формулировок → безопасное правило: **≥80 страниц**.
- Изображения обложки: CMYK, 100%, one layer, ≥300 DPI; шрифты встроены; не рекомендуются color profiles и spot colors (Pantone несовместим с POD); не смешивать color spaces. Минимальный кегль 7 pt.
- Barcode: можно загрузить свой или доверить KDP. Свой — вектор предпочтителен; растр 300 PPI; 100% black; рекомендуемый 2″×1.2″ (минимум 1.4″×0.8″); ≥0.25″ от корешка и обреза; сплошной белый фон; не «сплющивать» в.basic обложку. Если штрихкод не ваш, KDP ставит белый бокс 2″×1.2″ в **нижнем правом углу задней обложки**; оставленный там текст/картинки будут закрыты и могут привести к отказу. Книги, созданные после ноября 2025, не получают Transparency code.
- Cover Creator/Cover Studio: бесплатные инструменты KDP, добавляют ISBN-баркод; Cover Studio — только для новых книг — [Cover Creator](https://kdp.amazon.com/en_US/help/topic/G201113520); [Create a Paperback Cover](https://kdp.amazon.com/en_US/help/topic/G201953020).
- Проверка: flatten transparencies, embed fonts, удалить crop marks/color bars/шаблонный текст, снять security/encryption, ≥300 DPI, optimize PDF, проверить отсутствие пустых/пропущенных страниц.

**Inferences — пример расчёта для 8.5×11, 100 стр., white:**
- Корешок = 100 × 0.002252 = **0.2252″ (5.72 мм)** [расчёт по [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950)].
- Полная обложка: ширина = 0.125 + 8.5 + 0.2252 + 8.5 + 0.125 = **17.4752″**; высота = 0.125 + 11 + 0.125 = **11.25″** → при 300 DPI **≈5243 × 3375 px**. Для 60 стр. white: корешок 0.13512″, ширина 17.26012″.
- Крепление paperback — клееное (perfect binding): толщина корешка вычисляется из числа страниц × толщину бумаги; это косвенно подтверждено формулами KDP. Hardcover — case laminate, только 5 trim-сайзов, 75–550 стр., дороже; для раскраски исходно выбирается paperback (вывод/практика, не требование).

### Gaps
- Точный шаблон «barcode safe zone в пикселях» KDP выдаёт только в генераторе шаблонов после ввода параметров; в help-страницах даны дюймы.
- Нет официальной гарантии, что текст на корешке 79 страниц будет напечатан — формулировки расходятся; перед использованием проверять в Print Previewer.

## 6. Сколько страниц «правильно»: практика, воспринимаемая ценность, жалобы

### Takeaway
Официального «сладкого числа» нет. Практика рынка и арифметика KDP сходятся на **~100–125 страницах для 50–60 односторонних рисунков формата 8.5×11**: до 110 страниц печать стоит плоскую ставку, а листинг 2026 года с 30+ рисунками имеет 125 страниц. Ниже ~50 страниц книжка выглядит «тонкой» выше $6.99; выше 110 страниц маржа падает по $0.017/стр.

### Cited Findings
- Реальный листинг: 125 pages, 8.5×11, 30+ designs single-sided, ISBN 979-8172814228, «Independently published», Sept 2026 — [Amazon](https://www.amazon.com/Alcohol-Markers-Coloring-Book-Bleed-Through/dp/B0HJ6V2LY7). В блоке похожих: «100 Amazing Patterns» (18,526 оценок, #1 Best Seller in Mixed-Media Craft) $11.69; «Large Print Christmas Coloring Book… Over 50…» $9.99; «Comfy Corner…» $7.18 — [Amazon](https://www.amazon.com/Alcohol-Markers-Coloring-Book-Bleed-Through/dp/B0HJ6V2LY7) (блок «Customers who viewed…», прочитано в декабре 2026).
- KDP-порог 24 страницы — минимум, но 24 страницы = ~11 односторонних рисунков, что для покупателя выглядит неполной книгой (оценка/вывод).
- Жалобы/пожелания читателей (качественные): главным образом из-за маркеров; защита подложкой и односторонняя печать — [Color Lull](https://colorlull.com/blog/coloring-books-for-markers/), [Coloring Book Addict](https://coloringbookaddict.com/one-sided-coloring-books-adults/), [The Coloring Book Hub](https://thecoloringbookhub.com/learn/prevent-marker-bleed-through).
- Официально подтверждённая «ценовая развилка»: $9.98 → 50%, $9.99 → 60% на Amazon.com — [Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330). Ниже $9.99 при 60–110 страницах роялти ≈$0.66–$2.15; выше — ≈$3.15.

### Gaps
- Не найдено надёжного источника с разбивкой топ-раскрасок по page count (30/50/60/80/100/120) и корреляцией с отзывами; не стоит выдавать предпочтения покупателей за доказанный факт.
- Нет данных о том, что именно 100 или 120 страниц повышают конверсию; есть только стоимость, пример листинга и общая логика «больше рисунков = больше воспринимаемая ценность».

## 7. Итоговая рекомендация (синтез для параметра book.yaml)

### Takeaway
Оптимум при текущих тарифах: paperback 8.5×11, black ink + **white paper**, no bleed (или bleed только если контур идёт до края), single-sided макет, ~100–110 страниц, ≥300 DPI (2550×3300 px), price $9.99, glossy cover с автоматическим barcode.

### Cited Findings / Inferences (все цифры уже обоснованы выше)
- trim 8.5×11 (large) — [Set Trim Size, Bleed, and Margins](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6).
- B&W white 50–61 lb, печать $2.84 до 110 стр. — [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180); [Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340).
- Роялти при $9.99 ≈$3.15 (60%) — [Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330).
- 300 DPI / 650 MB / flatten / embed → [Paperback Submission Guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950); [Format Images](https://kdp.amazon.com/en_US/help/topic/G202169030).
- Обложка: PDF whole wrap, bleed 0.125″, barcode zone, spine ≥80 стр. — [Create a Paperback Cover](https://kdp.amazon.com/en_US/help/topic/G201953020); [Barcodes](https://kdp.amazon.com/en_US/help/topic/G5HDYGP4BXLX4RUW).
- Раскраска **не считается low-content** по классификации KDP — не ставить галочку Low-content; иначе отклонят — [Low-Content Books](https://kdp.amazon.com/en_US/help/topic/GGE5T76TWKA85DJM).
- Проверка перед загрузкой: Print Previewer + ручная проверка KDP — [Fix Paperback and Hardcover Formatting Issues](https://kdp.amazon.com/en_US/help/topic/G201834260).

### Gaps
- Требуется контрольный proof-тираж: KDP не гарантирует одинаковый вес бумаги и точность воспроизведения серого/контуров между типографиями — [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180); [Color Ink Options](https://kdp.amazon.com/en_US/help/topic/GX56BFPW4BKNPGFW).
