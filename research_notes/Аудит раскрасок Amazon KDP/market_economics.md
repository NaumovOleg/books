# Экономика и продажи раскрасок Amazon KDP (фокус: Amazon US, состояние на декабрь 2026)

**Обозначения достоверности, используемые ниже:** `[ОФИЦИАЛЬНО]` — документация Amazon/KDP; `[ДАННЫЕ]` — зафиксированный снимок публичных данных Amazon (список бестселлеров, BSR), но не реальные продажи; `[ОЦЕНКА]` — модельная оценка третьей стороны (BSR→продажи/выручка), не подтверждённая Amazon; `[КЕЙС]` — самоотчёт автора/издателя (не проверен); `[СТАРАЯ ДАТА]` — данные прошлых лет с указанием года. Все расчёты роялти ниже — арифметика автора записок по официальным тарифам KDP, а не числа, опубликованные Amazon.

---

## 1. Наблюдаемые данные: бестселлеры, BSR, Movers & Shakers / New Releases

### Takeaway
Публично доступны не продажи, а **позиции в рейтингах**: BSR в Books и подкатегориях, снимки топ-100 Best Sellers, New Releases и Movers & Shakers. На 06.11.2026 взрослый топ-100 содержал 42 книги с пометкой «Independently published», детский — 16; лидеры имели BSR в Books от ~21 до ~77, а медианный BSR подкатегорий взрослых раскрасок варьировался от ~5 400 (Animals) до ~51 000 (Comics & Manga). Продажи и выручка во всех источниках — модельные оценки с погрешностью.

### Cited Findings
- **[ДАННЫЕ, 06.11.2026]** Снимок двух списков Amazon.com (SerpApi, метод описан; сырой CSV опубликован): детский топ-100 — #1 Cozy Corner (Coco Wyo, Random House) BSR **#21 в Books**, 96 стр.; #2 Cozy Cuties BSR **#66**; #10 Big Book of Colouring: Animals (FairyWren) BSR **#246**, 127 стр.; #21 School Zone Big Preschool Workbook BSR **#675**. Взрослый топ-100 — #1 Large Print Easy Color & Frame – Calm (New Seasons) BSR **#77**, 64 стр.; #2 Cozy Girl Season (Jeanett Veronica, indie) BSR **#128**, 108 стр.; #3 Cozy Christmas (Coco Wyo) BSR **#130**; #4 Stress Relief (Coco Wyo, indie) BSR **#155**, 110 стр., 8 961 отзыв; #7 The Reverse Coloring Book BSR **#424**; #17 100 Flowers (Jade Summer) BSR **#860**, 206 стр., 17 549 отзывов. — [CrayonForge: метод и CSV](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026), [сырой CSV 06.11.2026](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/amazon-coloring-bestsellers-2026-11-06.csv). Продавец инструмента для KDP — заинтересованная сторона, но метод и первичные поля (ASIN, BSR, страницы) воспроизводимы.
- **[ДАННЫЕ, 06.11.2026]** Медианный BSR в Books для топ-50 десяти взрослых подкатегорий: Animals **5 435** (#1 = 155, #10 = 2 182), Flowers & Landscapes **5 556**, Religious & Inspirational **7 773**, Humorous **8 129**, Mandalas & Patterns **12 140**, Fantasy & Sci-Fi **14 407**, Fashion **32 645**, Cities & Architecture **40 816**, Science & Anatomy **49 594**, Comics & Manga **51 436**. Лучший «классический» мандаловый titre — BSR **8 177**; остальные классические мандалы хуже 21 000. — [CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026).
- **[ДАННЫЕ, 06.11.2026]** Форматы взрослого топ-100: 29 «cozy / cute, bold & easy» (все вышли в 2024–2026), 12 детальных nature/animals/fantasy/tattoo, 10 color-by-number (6 — 2026), 7 quotes/text, 7 sticker-by-number, 6 large-print simple (4 из них — в топ-30, лучший BSR 77), 4 anatomy/study (лучший 800), 2 monochrome. У 8.5×8.5 — 28 книг, у 8.5×11 — 16; 42/100 «независимые». Детский топ-100: 23 лицензионные книги, 16 indie; медиана страниц 84, у indie — 107 (12 из 16 — 100–110 стр., 12 из 16 — 8.5×11). — [CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026).
- **[ОЦЕНКА, 20.11.2026]** KDPTop (краулер Best Sellers, New Releases, Movers & Shakers и страниц книг;他自己 заявляет ±30% на книгу): категория Painting — 55% indie в топ-100, **88% indie в New Releases**, медианная цена **$9.99**, 68/100 книг $5–9.99; оценочная выручка топ-100 **$91 542/мес**, топ-10 = **65%**. Лидер Big Book of Colouring: Animals — BSR **#258**, $7.99, оценка **2 970 шт/мес** и **$23 730/мес**, 2 099 отзывов; Wishy Washy (water reveal) — BSR #1 714, $16.77, ~720 шт, $12 074/мес; Dot Markers Activity Book — BSR #1 536, $7.99, ~690 шт, $5 513/мес. — [KDPTop: Painting](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/) (20.11.2026, обновлено 29.11.2026).
- **[ОЦЕНКА, 15.11.2026]** Категория Religious & Inspirational coloring: оценочная выручка топ-100 **$173 571/мес**, top-10 = **43%**, 31% indie в бестселлерах и **73% indie в новинках**, медиана цены **$9.99** (IQR $7.90–11.57), медиана отзывов 253, но 29 книг имеют <50 отзывов; BSR лидеров: Color & Frame – Bible Psalms **#462** ($6.97, ~1 920 шт/мес), 100 Flowers **#1 040**, New 2026 Christmas Adult Coloring Book **#1 491** ($7.99, 53 отзыва, ~690 шт/мес). — [KDPTop: Religious](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/) (15.11.2026).
- **[ОЦЕНКА, 31.10.2026]** Новинки: за 7 дней в Arts, Music & Photography в списки бестселлеров вошли **197 книг**, из них **95 indie**; медианная цена **$11.99**, медианное число отзывов **0**; 84% имели <10 отзывов; Painting дал 22 из 197 прорывов. «Day zero» — медианное время до попадания в список. Данные не дают Units — они модельны. — [KDPTop: Arts Breakouts](https://kdptop.com/blog/arts-music-photography-breakouts-week/) (31.10.2026). Неделю спустя тот же crawl дал только **24 новых бестселлера**, 13 indie — то есть число прорывов сильно зависит от недели. — [KDPTop, 23.11.2026](https://kdptop.com/blog/arts-music-photography-breakout-books/).
- **[ОЦЕНКА, 29.11.2026]** keyword "christmas coloring book" (окно 30.10–28.11.2026, 200 бестселлеров с этими словами в title): октябрь 2026 — оценка **51 853 поиска Amazon** и **5 626 покупок** (конверсия 10.8%), рост поиска +113.9% м/м; **27 207** конкурирующих товаров в выдаче и **42 400** книг с этими словами в названии, замеченных за 30 дней. — [KDPTop keyword research](https://kdptop.com/research/keywords/christmas-coloring-book/) (29.11.2026). Amazon не публикует这样的 search volume — это оценка.
- **[ОЦЕНКА, 2023]** Book Bolt: >500 бестселлеров по «stress relief», средний BSR **254 242**; цены от **$3.50** до **$12.99**, средняя **$7.80**; №1 в нише — $7.99, BSR **357**, «около 686 продаж/мес» и «~$1 700 роялти». — [Book Bolt](https://bookbolt.io/how-to-create-pod-adult-coloring-books-for-stress-relief-using-book-bolt/) (16.08.2023). Роялти $1 700/686 ≈ **$2.48/шт** не воспроизводится из официальной формулы KDP для $7.99 (см. раздел 3) — считать недостоверным.
- **[ПРЯМОЙ ИСТОЧНИК НЕДОСТУПЕН]** Прямая загрузка страницы Amazon Best Sellers (`amazon.com/Best-Sellers-Books-Coloring-Books/zgbs/books/11357541011`) вернула HTTP 503; поэтому все цифры списков выше — через описанные краулеры, а не через прямой просмотр Amazon в момент исследования.

### Inferences
- Реалистичные «хорошие» BSR для взрослой раскраски: **~100–1 500 в Books** у лидеров подкатегорий; **~2 000–15 000** у заметных книг в Animals/Flowers/Religious; **>20 000** у остальных подкатегорий. Для детской раскраски лидеры — **~20–1 000** в Books, но там много лицензионных брендов.
- Присутствие indie широко (42/100 во взрослом списке) не означает лёгких продаж: 65% выручки Painting забирает топ-10, а в Religious — 43%.
- Movers & Shakers/New Releases полезны как индикатор оборачиваемости (88% indie среди новинок Painting; 197 прорывов за неделю), но bootstrap-метрика «days to chart = 0» отражает.launch spike, а не устойчивый спрос.
- 100-страничный кластер у детских indie-книг (12 из 16) совпадает с плоской зоной печати KDP — но источник прямо предостерегает, что список не доказывает причинность.

### Gaps
- Прямая страница `amazon.com` была недоступна (503) → нельзя независимо подтвердить цены и BSR «на сейчас» без SerpApi/краулера; все снимки датированы и быстро устаревают.
- Нет ни одной публичной цифры **реальных unit sales** для конкретной раскраски (Amazon их не раскрывает); все «продажи» в источниках — модельные.
- Не найдено достоверного публичного дампа сдвигов Movers & Shakers именно для раскрасок (без модельных оценок).
- Методика KDPTop «±30% на книгу» заявлена, но не верифицирована независимо.

---

## 2. Hard sales evidence: кейсы с раскрытыми цифрами (что действительно зафиксировано)

### Takeaway
Раскрытые самоотчёты дают огромный разброс: от 2 продаж за 20 дней и ~$2/мес до ~$13 746 роялти в год на две книги. Типичный результат новичка — единицы—десятки копий в месяц; крупные суммы достигаются либо многолетним портфелем, либо редким hit'ом, и часто окупаются рекламой.

### Cited Findings
- **[КЕЙС, 2015]** Jenean Morrison (CreateSpace, предшественник KDP): >**91 000 копий** и почти **$500 000** роялти с лета 2012; только в 2015 — **$329 000** роялти и международные издания в шести странах. — [Business Insider](https://www.businessinsider.com/jenean-morrison-adult-coloring-books-2015-12) (08.12.2015). Это пик первого бума и профессиональный художник, не показатель сегодняшнего старта.
- **[КЕЙС, частично подтверждён, 2025]** Six-year KDP publisher «Samazonkdp» по видео с живым дашбордом: две AI-раскраски дали **$13 745.78 роялти за 2025**,Advertising ~**$3 589**, чистый результат **$10 155**; ACOS 22–27%. Третья сторона пересказывает видео, скриншоты не проверялись автором записок. — [ProvenStartups via LumexForge](https://aisidehustles.lumexforge.com/case/ai-coloring-books-amazon-kdp) (13.06.2026, пересмотрено 17.10.2026).
- **[КЕЙС, самоотчёт + дашборд-логика, 2025–2026]** Carlos Arbeláez (Колумбия, 30 опубликованных раскрасок): $9.99 → **$3.15 валовой роялти** за экземпляр (точно совпадает с расчётом по официальным тарифам для 100-стр. 8.5×11 B&W), удержание 30% (→ ~$2.21 на руки); лучший тайтл Gaming Girl — **54 шт. и $157 роялти в декабре 2025**, остальные месяцы намного ниже; Sponsored Display: 22 клика, 2 покупки, $10.55 расхода, ACOS **52.8%** → убыток даже до налогов; себестоимость генерации книги ~$7, окупается 3 продажами (или 4 после удержания). — [KDP Coloring Book Studio](https://kdpcoloringbook.com/es/blog/realidad-vender-libros-colorear-amazon-kdp) (30.08.2026); [краткая выжимка](https://aisidehustles.lumexforge.com/case/gaming-girl-ai-coloring-books-kdp-157-best-month) (20.11.2026). Автор продаёт инструмент для создания раскрасок — конфликт интересов.
- **[КЕЙС, самоотчёт, 2025]** Ally Gibson, 30 раскрасок в каталоге из 47 книг: май 2025 — **127 книг всего**, из них **7 раскрасок = 61 шт.**, общий доход KDP **$257.89** (после ads $28.62 — $229.27); ACOS 12.06%, CPC $0.10; цены повышены до $9.99+; Krank.: $151.87 (март), $203.69 (апрель). — [Brainstorming in Motion](https://www.brainstorminginmotion.com/may-2025-amazon-kdp-income-report/) (06.06.2025). Это один из немногих кейсов с разделением по типу книги.
- **[КЕЙС, самоотчёт, 2023]** 20 раскрасок за 7 месяцев: **534 продажи**, выручка **£1 384.29**, реклама ~**£723**, MidJourney ~£170, чистая прибыль **£491.29**, после UK-налога 40% — **£294.77**; топ: Dinosaurs in Space 223 шт./£603, Lucha Libre 93 шт.; автор заключил, что для £1 000/мес нужно ~194 книги. Стартовали в ноябре 2022 — декабрьский всплеск, затем спад. — [Magica: разбор видеоотчёта](https://magica.com/youtube-summarizer/income-report-how-20-coloring-books-performed-on-amazon-kdp-Q-jRtiRBQ1o) (17.07.2023).
- **[КЕЙС, самоотчёт, 2024–2025]** Reddit r/KDP: «2 раскраски за 20 дней без рекламы» (08.06.2025) — [ reddit](https://www.reddit.com/r/KDP/comments/1l62pio/i_sold_two_c_o_l_o_r_i_n_g_books_in_20_days/); «4 раскраски, первые 3 месяца — 0 продаж, последние 5 месяцев — в среднем 2 экз./мес у одной книги» (30.11.2024) — [reddit](https://www.reddit.com/r/KDPLowContent/comments/1flkqb8/about_how_long_did_it_take_for_you_to_make_your/); «после 3 лет в раскрасках: $3k продаж в декабре, ~$300 ads; контент одной книги стоит $400–500 и столько же рекламы, гарантий нет» (02.01.2025) — [reddit](https://www.reddit.com/r/KDP/comments/1hpovfx/is_amazon_kdp_still_profitable_in_2025/).
- **[КЕЙС, самоотчёт, 2025]** Renee Clancy: «Inspirational Swear Word Coloring Book» — **431 продажа менее чем за месяц** при $7.99 (~$3 443 выручки); автор называет это hit'ом. — [Renee Clancy](https://www.reneeclancy.com/blog/introducing-the-inspirational-swear-word-coloring-book-for-adults) (20.03.2025).
- **[КЕЙС, самоотчёт, 2026]** 22-летний автор, 234 книги (в основном раскраски и word search): выручка месяца **$1 258.50**, расходы **$438**, чистая прибыль **$820.19** (~3.5% отдачи на книгу в месяц). — [BookCreatorStudio](https://bookcreatorstudio.com/guides/kdp-side-hustle-case-study) (13.07.2026); пересказ Reddit-поста, первичный скриншот не проверен.
- **[КЕЙС, самоотчёт, 2026]** Ivanka Wright: октябрь 2026 — **$3 582.17** на детских раскрасках; $12/книгу, «~$7 на книгу» и 500 шт/мес для $3 500. — [Medium](https://medium.com/@ivankawright/how-i-started-selling-coloring-books-on-amazon-kdp-and-made-3-582-in-one-month-dcd8b9bf4c1c) (20.10.2026). Без скриншотов; цена $12 при 60% и печати ~$2.84 даёт ~$4.36, а не $7 — цифры внутренне несогласованы.

### Inferences
- Разброс результатов на 4–5 порядков; «типичный» новый тайтл — 0–10 копий/мес первые месяцы, а не 700.
- Даже при 500 шт/мес валовая маржа ~$3/шт легко съедается ads: ACOS считается от **выручки**, а не от роялти; при $7.99 в US с 50%-й ставкой реальная маржа ~$1.16 (см. раздел 3) — advertising >$1/клика делает кампанию убыточной.
- Устойчивые деньги в кейсах связаны с (а) портфелем десятков книг, (б) узнаваемой серией/брендом (Coco Wyo, Jade Summer — см. раздел 1), (в) уникальным форматом (water reveal, sticker-by-number), а не с «AI за 10 минут».
- Оценки «$1 700 роялти» из Book Bolt и «~$7/книгу» из Medium не проходят арифметической проверки — относить к маркетинговым заявлениям.

### Gaps
- Нет верифицированных (скриншот KDP + даты + SKU) данных о продажах конкретной раскраски за 12+ месяцев, которые можно было бы назвать репрезентативными.
- Нет данных о доле возвратов/отзывов с жалобами на качество AI-иллюстраций и её влиянии на продажи.
- Не найдено надёжного распределения доходов (median/p90) по авторам раскрасок — только отдельные анекдоты.

---

## 3. Цены по сегментам и экономика роялти KDP (Amazon US)

### Takeaway
Формула KDP: `(ставка роялти × цена без налогов) − печать`. В US ставка **50% при цене ≤ $9.98** и **60% при ≥ $9.99**; Expanded Distribution — **40%**. Ключевая развилка: $7.99 даёт 50%, а не 60%, поэтому $9.99 — не «круглая цена», а порог роялти. Ч/б 100-стр. 8.5×11 стоит плоские $2.84 → роялти **$3.15**, а цветной interior той же толщины стоит $5.02 (standard) или $9.00 (premium) и требует цены $15+.

### Cited Findings
- **[ОФИЦИАЛЬНО, доступ 01.12.2026]** Paperback Royalty: `(Royalty rate × list price) − printing costs`; Expanded Distribution = **40%** минус печать; US: 50% при ≤ **$9.98**, 60% при ≥ **$9.99** (UK ≥£7.99, CA ≥13.99 CAD, DE/FR/IT/ES/NL/IE/BE ≥€9.99, JP ≥¥1 000, PL ≥40 PLN, SE ≥110 SEK). Примеры Amazon: $15, 333 стр., regular B&W → $4.00; $9.99, 300 стр. → **$1.39**; $9.98 → **$0.39**. Customer discount below list price не меняет роялти; максимум $250 на Amazon.com. — [KDP Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), [Print Book Pricing Page](https://kdp.amazon.com/en_US/help/topic/G8BKPU9AGVZSF9QF).
- **[ОФИЦИАЛЬНО, доступ 01.12.2026]** Peчать, Amazon.com: ч/б white/cream **24–110 стр. — плоские $2.30 (regular) / $2.84 (large)**; >110 стр. — **$1.00 + $0.012/стр.** (regular) или **$1.00 + $0.017/стр.** (large); groundwood: $2.23/$2.75 и $1 + $0.0114/$0.0162; premium color 24–40 стр. — $3.60/$4.20 flat, 42–828 — $1 + $0.065/$0.08; standard color 72–600 — **$1 + $0.0255/$0.0402**. Large trim = ширина >6.12" **или** высота >9" (то есть 8.5×11 **и** 8.5×8.5 — оба large). Bleed и тип обложки на цену не влияют. — [KDP Paperback Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340), [Print Options](https://kdp.amazon.com/en_US/help/topic/G201834180).
- **[ОФИЦИАЛЬНО]** Минимальная цена = печать / ставка (50% или 60%); пример: 300-стр. ч/б regular $4.60 → при 60% минимум $7.67. — [KDP Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340).
- **Расчёт автора записок по официальным тарифам (Amazon.com, 60% при $9.99; 50% при $7.99):**

| Формат (interior) | Печать | Роялти при $7.99 (50%) | Роялти при $9.99 (60%) | Роялти при $12.99 (60%) |
|---|---|---|---|---|
| 6×9, 100 стр., ч/б | $2.30 | $1.70 | **$3.69** | $5.49 |
| 6×9, 120 стр., ч/б | $2.44 | $1.56 | **$3.55** | $5.35 |
| 6×9, 200 стр., ч/б | $3.40 | $0.60 | **$2.59** | $4.39 |
| 8.5×11, 100 стр., ч/б | $2.84 | **$1.16** | **$3.15** | $4.95 |
| 8.5×11, 108 стр., ч/б | $2.84 | $1.16 | $3.15 | $4.95 |
| 8.5×11, 120 стр., ч/б | $3.04 | $0.96 | **$2.95** | $4.75 |
| 8.5×11, 150 стр., ч/б | $3.55 | $0.45 | $2.44 | $4.24 |
| 8.5×11, 200 стр., ч/б | $4.40 | −$0.41 (цена ниже минимума) | $1.59 | $3.39 |
| 8.5×11, 72 стр., standard color | $3.89 | $0.10 (юридически возможно, маржа мизерная) | $2.10 | $3.90 |
| 8.5×11, 100 стр., standard color | $5.02 | недоступно | $0.97 | $2.77 |
| 8.5×11, 100 стр., premium color | $9.00 | недоступно | −$3.01 (ниже минимума) | −$1.21; нужна цена ≥ ~$15.00 |
| 8.5×11, 40 стр., premium color | $4.20 | −$0.20 | $1.79 | $3.59 |

Источник тарифов — [KDP Printing Cost](https://kdp.amazon.com/en_US/help/topic/G201834340) и [Paperback Royalty](https://kdp.amazon.com/en_US/help/topic/G201834330), прочитано 01.12.2026; все значения округлены до центов. Перекрёстная проверка: независимый калькулятор даёт для 120-стр. 8.5×11 ч/б $3.04, standard color $5.82, premium color $10.60 — [Book Math Tools](https://bookmathtools.com/kdp-printing-cost-calculator/) (доступ 01.12.2026); для 100-стр. 8.5×11 standard color $5.02 и premium $9.00 — [Octozia](https://octozia.com/calculators/kdp-cost-calculator) (доступ 01.12.2026). Небольшое расхождение 110 стр.: примечание справки относит 110 стр. к flat-тарифу, но калькуляторы KDP-совместимых сервисов считают 110 стр. уже по $0.017/стр. ($2.87 против $2.84) — [BookPrint Tools](https://bookprinttools.com/calculators/book-printing-cost-calculator/) (доступ 01.12.2026).
- **[ДАННЫЕ / ОЦЕНКА, цены, 2026]** Painting: медиана **$9.99**, IQR $7.99–10.48; 68/100 книг $5–9.99, 21 — $10–14.99, 7 — $15+; премиум-формат water reveal $16.77 — [KDPTop](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/) (20.11.2026). Religious & Inspirational: медиана $9.99, IQR $7.90–11.57 — [KDPTop](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/) (15.11.2026). Arts breakouts, медиана $11.99, две трети прорывов $5–14.99 — [KDPTop](https://kdptop.com/blog/arts-music-photography-breakouts-week/) (31.10.2026). Stress-relief adult, 2023: средняя $7.80, диапазон $3.50–12.99 — [Book Bolt](https://bookbolt.io/how-to-create-pod-adult-coloring-books-for-stress-relief-using-book-bolt/) (16.08.2023). Детские indie в топ-100 (06.11.2026): 68–110 стр., 12/16 — 8.5×11 — [CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026).

### Inferences
- **$9.99 — оптимум для US-раскраски:** скачок ставки 50%→60% даёт +$1.29 к роялти при переходе с $9.98 на $9.99 (с $2.16 на $3.15 при печати $2.84). Это объясняет, почему медиана категорий = $9.99.
- **Сладкая зона producing:** 100–110 страниц, 8.5×11 (или 8.5×8.5), ч/б → печать плоские $2.84 и маржа $3.15 при $9.99. 111+ страниц добавляют ~$0.017/стр. и не дают автоматического спроса; 150 стр. съедают ~$0.71 маржи, 200 стр. — ~$1.56.
- **Компакт 6×9 экономит $0.54 на 100 стр.** ($2.30 против $2.84), но 8.5×11 доминирует в топе детских indie-книг — экономия печати не главный драйвер выбора формата.
- **Цветной interior экономически неподходящ для раскраски** (и нужен лишь reverse coloring/photo-книгам): при 100 стр. 8.5×11 standard color цена $12.99 даёт $2.77, а $9.99 — всего $0.97; premium color требует цены ~$15+ только для нулевой маржи.
- **Expanded Distribution (40%)**, по официальному примеру, снижает роялти 333-стр. книги с $4.00 до $1.00 — важно при оценке «общего» дохода по всем маркетплейсам.
- Удержание 30% для не-US резидентов и VAT в EU/UK уменьшают «на руки» ещё сильнее (кейс Карлоса: $3.15 → $2.21).

### Gaps
- Не найдено official KDP-статистики реальных средних роялти по категории «coloring books»; все цены — снимки сторонних краулеров.
- Не проверено, как KDP обрабатывает 110-ю страницу в текущем калькуляторе (справка и калькуляторы расходятся на ~$0.03).
- Не учтены advisory-платы, VAT/GST и price-match по конкретным marketplaces, кроме общих правил KDP.
- Не найдены надёжные данные о влиянии формата 8.5×8.5 square на конверсию относительно 8.5×11 (только доли в топе).

---

## 4. Насыщенность vs недообслуженность, «вечнозелёные» темы и размер рынка

### Takeaway
Рынок одновременно **растёт** (США: 16.7 млн детских coloring/activity в 2025, +18%) и **сильно концентрирован** (топ-10 = 43–65% оценочной выручки категорий; один бренд Coco Wyo — ~25% всех раскрасок в США в 2026). Насыщены «generic adult coloring», мандалы и сезонные Holiday-темы; недообслужены — узкие activity-форматы и конкретные аудитории, но это не «пустые» ниши, а ниши с низким BSR-порогом входа.

### Cited Findings
- **[ОФИЦИАЛЬНО-ИНДУСТРИАЛЬНО, 14.08.2026]** Publishers Weekly со ссылкой на Circana BookScan: печатные продажи **детских coloring/activity в США 2025 = 16.7 млн экз., +18%** к 2024 против +3% у детских книг в целом; до 23.05.2026 юниты всё ещё +18% к прошлому году. Coco Wyo (вьетнамский коллектив, с 2024 — Random House; самоиздавался с 2020) занимает **≈25% всех раскрасок, проданных в США в 2026**. — [Publishers Weekly](https://www.publishersweekly.com/pw/by-topic/industry-news/publisher-news/article/101056-hot-activity-book-sector-offers-screen-free-fun.html) (14.08.2026); подтверждение тренда — [Raugust Communications](https://www.raugustcommunications.com/cozy-and-collaborative/) (01.10.2026).
- **[ОФИЦИАЛЬНО-ИНДУСТРИАЛЬНО, 09.01.2026]** Circana BookScan: всего печатных книг в США 2025 — **762.4 млн экз., +0.3%**; детская nonfiction +3.6%, YA nonfiction +3.8%. То есть рост раскрасок в ~6 раз быстрее рынка. — [Publishers Weekly](https://www.publishersweekly.com/pw/by-topic/industry-news/financial-reporting/article/99417-print-book-sales-rose-slightly-in-2025.html) (09.01.2026).
- **[СТАРО, 2015–2016]** Nielsen BookScan: взрослые раскраски в США **1 млн (2014) → 12 млн (2015)**, число тайтлов 300 → 2 000+; пик **декабрь 2015 — ~3 млн экз.** — [Statista](https://www.statista.com/statistics/531094/adult-coloring-books-sales-usa/) (релиз 03.2016), [BookBrowse](https://www.bookbrowse.com/news/detail/index.cfm/news_item_number/1796/news/adult-coloring-book-sales-increase-12fold-to-12-million-in-2015) (23.03.2016), [CNN](https://www.cnn.com/world/cozy-coloring-adults-calm-spc) (09.10.2025). В 2016 — 14 млн, затем резкий спад в 2017 (crafts/art) — [Dataintelo](https://dataintelo.com/report/adult-coloring-book-market) (обновлено 27.09.2026).教训: бума не повторяются линейно.
- **[ОЦЕНКА платных отчётов, противоречивые цифры]** Разброс оценок глобального рынка взрослых раскрасок в 3–5 раз: TechSci — **$151.23 млн (2024) → $320.45 млн (2030), CAGR 9.56%** ([LinkedIn-анонс](https://www.linkedin.com/pulse/adult-coloring-book-market-size-share-20242030f-edjyc), 19.08.2025) и **$152.57 млн (2025) → $266.04 млн (2031), CAGR 9.71%** ([Research and Markets / TechSci](https://www.researchandmarkets.com/reports/6075047/adult-coloring-book-market-global-industry), 05.2026); Bosson Research — **$500.55 млн (2024), CAGR 5.5%** ([MarketResearch.com](https://www.marketresearch.com/Bosson-Research-v4252/Global-Adult-Coloring-Book-Research-42149243/), 27.08.2025); Dataintelo — **$250 млн (2025) → $340.7 млн (2034), CAGR 3.5%** ([Dataintelo](https://dataintelo.com/report/adult-coloring-book-market), 27.09.2026); PW Consulting — **$795.5 млн (2025) → $1.065 млрд (2032), CAGR 4.25%** ([PW Consulting](https://pmarketresearch.com/hc/adult-coloring-book-market/), 20.06.2026). Единой методики нет; использовать только как порядковый ориентир.
- **[ОЦЕНКА, насыщенность, 11.2026]** Painting: 55% indie в топ-100 но **88% indie в новинках**, opportunity score **32/100**, топ-10 = 65% выручки, медиана 79 отзывов — [KDPTop](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/) (20.11.2026). Religious: 31% indie в топ-100, 73% в новинках, score **36/100**, turnover топ-100 всего **9%** — [KDPTop](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/) (15.11.2026). Keyword «christmas coloring book»: 27 207 товаров в выдаче, 42 400 книг с этим словом в заголовке — [KDPTop](https://kdptop.com/research/keywords/christmas-coloring-book/) (29.11.2026).
- **[ДАННЫЕ, форматы, 06.11.2026]** Cozy/bold-and-easy — самая крупная группа взрослого топа (29 книг, **все 2024–2026**) и 4 из 6 large-print — в топ-30; color-by-number — 10 книг, 6 из them 2026. Классические мандалы отстают: медиана BSR подкатегории Mandalas & Patterns **12 140** против **5 435** у Animals; лучший «традиционный» мандаловый тайтл — BSR **8 177**. Анатомия/учебные раскраски — «вечнозелёная» ниша (Kaplan Anatomy BSR **#800**, 384 стр.; The Human Body Coloring Book DK **#2 128**), но медиана подкатегории Science & Anatomy **49 594** — [CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026).
- **[ДАННЫЕ, 06.11.2026]** Детский список: 23/100 — лицензионные бренды (Bluey, KPop Demon Hunters, Disney, Pokémon, Mario), 16/100 — indie с узкими аудиториями (dot markers, scissor skills, первая раскраска для малышей) — [CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/) (11.11.2026).
- **[ОФИЦИАЛЬНО, 2026]** KDP трактует coloring books как **не low-content** (нужен ISBN, низкоконтентный чекбокс не ставится) — [CrayonForge разбор правил KDP](https://crayonforge.com/blog/is-a-coloring-book-low-content-on-amazon-kdp/) (30.11.2026); вторичный источник, но практически значимо.
- **[ОЦЕНКА, 2025]** Кейс Карлоса: «Halloween, Christmas, Valentine's concentrates demand in small windows; generic entries are saturated, need a differentiated angle» — [KDP Coloring Book Studio](https://kdpcoloringbook.com/es/blog/realidad-vender-libros-colorear-amazon-kdp) (30.08.2026).

### Inferences
- «Evergreen» в этом niche = **утилитарная форма с чёткой аудиторией** (large-print для seniors, анатомия/обучение, dot markers/toddler, ежедневные cozy-сцены), а не тема «mandalas» или «stress relief» как таковая.
- Cozy/bold-and-easy — **текущий тренд 2024–2026**, а не вечнозелёный сегмент; его лидеры связаны с брендами (Coco Wyo ≈25% рынка США), так что копирование стиля не даёт трафика.
- Насыщенность измеряется не числом книг, а концентрацией: 42–55% indie в топе при 43–65% выручки у топ-10 = «много мелких игроков при одном-largehit».
- Недообслуженность лучше искать через BSR хвоста подкатегории (#20–#50), а не через отсутствие ключевого слова: 27k конкурентов при 51k поисков — это не «пусто», а высокая конкуренция при реальном спросе.

### Gaps
- Не найдено авторитетного исследования, которое прямо называло бы конкретные «underserved» подниши с подтверждённым дефицитом предложения (все такие списки — мнения авторов инструментов).
- Нет данных о доле KDP/indie **в продажах** (не в списках) раскрасок в США — только в топ-100.

---

## 5. Сезонность и тайминг запуска

### Takeaway
Спрос по Google/Semrush и Amazon резко сезонен: ноябрь–декабрь — пик, апрель–лето — минимум; у «christmas coloring book» поиск в октябре 2026 вырос на +113.9% м/м. Практика: сезонную книгу нужно публиковать за 2–3 месяца до пика (август–сентябрь для Halloween/Christmas), а декабрьские цифры нельзя экстраполировать на год.

### Cited Findings
- **[ОЦЕНКА Semrush/Google Trends, обновлено 13.11.2026]** «coloring book», США: среднее **37 000** запросов/мес; ноябрь и декабрь 2025 — **57 000** (индекс 100), январь 2026 — 38 000 (67), апрель 2026 — **26 000** (45), май–сентябрь — 31 000 (55), октябрь — 38 000 (67). Мир — 370 000/мес, США — 10% мирa; CPC $0.90; Google Ads Keyword Planner — 74 000/мес, competition HIGH. — [KWS Trends](https://www.kwstrends.com/keywords/us/coloring-book) (13.11.2026). Оценки Semrush, не сырые Google Trends.
- **[ОЦЕНКА, 2026]** Нормализованный Google Trends для «adult colouring book»: сентябрь **56** → ноябрь **71** → декабрь **93** → январь **53** → летний минимум **32–40**; январь выше летнего уровня (новогодний wellness). — [Accio](https://www.accio.com/wow/business-the-coloring-book-trend.html) (24.07.2026, обновлено 27.10.2026; агрегатор 18 источников, доверие низкое). Другие агрегаторы: пик в декабре, Google ~40.5k/мес, Amazon ~102.3k/мес — [Treendly](https://treendly.com/trend/coloring-books) (доступ 01.12.2026).
- **[ОЦЕНКА Amazon, 29.11.2026]** «christmas coloring book»: октябрь 2026 — 51 853 поиска, 5 626 покупок, конверсия 10.8%, +113.9% м/м; пик — ноябрь–декабрь — [KDPTop](https://kdptop.com/research/keywords/christmas-coloring-book/) (29.11.2026).
- **[ДАННЫЕ снимков + ОЦЕНКА]** Взрослый топ-100 от 06.11.2026 уже содержит сезонные хиты: Cozy Girl Season #2 (BSR 128, вышла 04.08.2025), Cozy Christmas #3 (BSR 130), Cozy Girl Christmas #5 (BSR 335), New 2026 Christmas Adult Coloring Book #25 (BSR 1 165); детский топ — Cozy Countdown advent (BSR 195, 576 стр., вышла 01.09.2026), Cozy Season (BSR 585, 08.09.2026) — [CSV CrayonForge](https://crayonforge.com/blog/best-selling-coloring-books-on-amazon/amazon-coloring-bestsellers-2026-11-06.csv) (06.11.2026). To есть к ноябрю сезонные позиции уже заняты.
- **[КЕЙС, 2025–2026]** Carlos: продажи росли в сентябре–декабре; Gaming Girl — **54 шт/$157 в декабре 2025**, остальные месяцы «гораздо ниже»; не рекомендует projecting декабрь на средний месяц — [KDP Coloring Book Studio](https://kdpcoloringbook.com/es/blog/realidad-vender-libros-colorear-amazon-kdp) (30.08.2026). Аналогично 20-книжный отчёт 2023: декабрьский стартовый всплеск, subsequent спад — [Magica](https://magica.com/youtube-summarizer/income-report-how-20-coloring-books-performed-on-amazon-kdp-Q-jRtiRBQ1o) (17.07.2023). В Reddit-кейсе декабрь дал $3k при обычно much lower — [reddit](https://www.reddit.com/r/KDP/comments/1hpovfx/is_amazon_kdp_still_profitable_in_2025/) (02.01.2025).
- **[МНЕНИЕ, 2026]** Google Trends guidance: «большой сезонный пик → публиковать за 2–3 месяца до пика»; Halloween — interest растёт в сентябре, падает в ноябре, публиковать к августу — [LowContentBook](https://www.lowcontentbook.co/2026/04/how-to-use-google-trends-to-find-low.html) (07.04.2026). Агрегатор: «Christmas/Halloween — list by August–September; evergreen launches in January keep selling through Q1» — [Accio](https://www.accio.com/wow/business-amazon-kdp-coloring-book-trends-2026.html) (28.07.2026). У детей — дополнительный летний/back-to-school пик (июнь–август и ноябрь) — [Accio](https://www.accio.com/business/colouring_book_trend_tiktok) (2025).

### Inferences
- Оптимальный календарь: **июль–август** — загрузка/индексация Halloween-книг; **август–сентябрь** — рождественских; **январь–февраль** — evergreens (новогодний wellness); публикация «в декабре» опаздывает.
- Пик BSR в декабре смещает все пороги: одна и та же позиция BSR 30 000 в декабре соответствует большему числу копий, чем в феврале — сезонную BSR-кривую нельзя использовать как годовую.
- Январь остаётся заметно выше летнего дна → книгу «на послепраздничный период» можно не откладывать; evergreen-тайтлы можно запускать в январе.

### Gaps
- Прямые сырые данные Google Trends (values by week) не получены — только пересказы агрегаторов; точные недельные коэффициенты сезонности для KDP неизвестны.
- Нет надёжных данных об оптимальном «возрасте» книги перед пиком (сколько недель индексации нужно).

---

## 6. Насколько BSR — надёжный прокси продаж (конкретные оговорки)

### Takeaway
Amazon прямо говорит, что BSR — **относительный, не абсолютный** показатель, неточно отражающий активность и несравнимый между категориями; все «BSR → продажи» цифры — чужие модели без официальной формулы. BSR пригоден для сравнения книг внутри одной категории/формата/маркетплейса и в порядке величины, но не для точного прогноза дохода.

### Cited Findings
- **[ОФИЦИАЛЬНО, доступ 01.12.2026]** KDP Sales Ranking: рейтинги основаны на «customer activity relative to other books», обновляются как минимум раз в день (изменения видны до 2 дней), отражают recent + historical activity с большим весом недавней; отменённые заказы не учитываются; **«Monitoring your book's Amazon Sales Rank… is not an accurate way to track your book's activity or compare its activity in relation to books in other categories»**; rank может меняться при неизменных продажах, если меняются другие книги; **один sale у низкообъёмной книги может сильно сдвинуть rank**, у популярной — почти нет; у каждого формата (ebook/paperback/hardcover/audiobook) свой BSR, но **Books category ranks агрегируют активность всех форматов тайтла**; Top-100 Books — только Paid; gift-продажа учитывается, только если подарок активирован в течение 24 часов. — [KDP Sales Ranking](https://kdp.amazon.com/en_US/help/topic/G201648140).
- **[ОФИЦИАЛЬНО]** Timelines: rank обновляется hourly, но может занять **24–48 ч** после первой продажи; при смене категорий — до **1 недели**. — [KDP Timelines](https://kdp.amazon.com/en_US/help/topic/G202173620).
- **[ОФИЦИАЛЬНО, 2026]** «Book trends data» (количество customers, взаимодействовавших с книгой за 30 дней) — **не sales report** и с данными отчёта несравнимо; feature тестируется и показывается не всем. — [KDP Book Trends Data](https://kdp.amazon.com/en_US/help/topic/G3WC49TM63DUM4VW). Это ещё один要做好: «observable signal», который нельзя приравнивать к продажам.
- **[ОЦЕНКА, 09.10.2026]** Нет официальной формулы; «order of magnitude» и «relative comparison» (один категория/формат/маркетплейс/инструмент) — достижимы, **точный monthly count недостижим ни для одного инструмента**. — [KDP Quick Scout](https://www.kdpquickscout.com/blog/kdp-sales-estimates-accuracy/) (09.10.2026). Аналогично: «Amazon never publicly shares this data, all tools estimate it» — [reddit r/KDP](https://www.reddit.com/r/KDP/comments/1n91cn2/have_you_searched_your_own_books_on_kdspy_or/) (05.09.2025, комментарий 03.10.2026). Reddit: Publisher Rocket «might be the best at guessing», но «not very accurate» — [r/selfpublish](https://www.reddit.com/r/selfpublish/comments/yfp8tf/hi_guys_how_accurate_are_estimators_for_sold/) (28.10.2022).
- **[ОЦЕНКА, низкая доверительность — SEO-сайт]** Заявленные полосы точности: BSR 1 000–500 000 — ±15–25%; 100–1 000 — ±25–40%; 500 000–1 000 000 — ±50%; >1 000 000 — оценка бесполезна. Якоря: BSR 5 000 ≈ 10 шт/день, 50 000 ≈ 1/день, 100 000 ≈ 0.5/день, 500 000 ≈ 0.1/день (модель log-log по self-reported данным, калибровка под раскраски заявлена, но не доказана). — [BookIllustrationAI](https://bookillustrationai.com/blog/coloring-book-sales-estimation-how-it-works) (09.05.2026), [калькулятор](https://bookillustrationai.com/tools/kdp-bsr-sales-estimator) (09.2026). Эти цифры **не верифицированы** — использовать только как порядок величины.
- **[ОЦЕНКА, 31.10.2026]** Проблема «snapshot is not a month»: две книги с BSR 15 000 сегодня могут иметь полностью разные реальные месяцы (стабильная vs один удачный week); усреднение BSR помогает частично. — [PublishFlow](https://publishflow.ai/knowledge-hub/blog/why-bsr-sales-estimates-are-wrong/) (31.10.2026).
- **[ОЦЕНКА, 2026]** KDPTop прямо указывает ±30% на книгу в своих моделях Sales Rank → units/revenue — [KDPTop Painting](https://kdptop.com/blog/amazon-painting-category-kdp-analysis/) (20.11.2026), [KDPTop Religious](https://kdptop.com/blog/religious-inspirational-coloring-books-kdp/) (15.11.2026).
- **[ПРАКТИЧЕСКИЙ МЕТОД]** Валидация: усреднить ежедневный BSR за 30–60 дней, взять реальные units из KDP Reports → Statements → Prior Months' Royalties, посчитать коэффициент калибровки (факт/оценка) и пересматривать его ежеквартально — [BookIllustrationAI](https://bookillustrationai.com/blog/coloring-book-sales-estimation-how-it-works) (09.05.2026). Источник заинтересован (продаёт инструмент), но процедура здравая.

### Inferences
- Для аудита рынка корректно сравнивать **только подкатегорию + формат + Amazon.com в один день** (например, median BSR Animals 5 435 vs Mandalas 12 140) и делать вывод «больше/меньше», а не «N копий».
- Границы применимости: BSR <~1 000 — высокая волатильность и виральные всплески; 500 000+ — продажи дискретными пачками; сезонный декабрь сжимает шкалу.
- Книги с 0–50 отзывами в топе (84% breakout-ов с <10 отзывов) показывают: BSR и review count — разные оси; review count не является порогом попадания в список, но BSR-бейдж не гарантирует удержания.
- Единственный надёжный proxy продаж для конкретной книги — собственный KDP-отчёт по units; для чужой книги — только интервал «порядок величины».

### Gaps
- Amazon не публикует ни формулу BSR, ни unit sales, ни search volume — верификация невозможна.
- Не найдено независимого аудита точности Publisher Rocket / Helium 10 / Book Bolt именно на раскрасках с сопоставлением с KDP-отчётами (кроме анекдотов на Reddit).
- Неизвестно, как именно агрегируются форматы в Books category rank и как это искажает сравнение раскраски (только paperback) с mixed-format конкурентами.
