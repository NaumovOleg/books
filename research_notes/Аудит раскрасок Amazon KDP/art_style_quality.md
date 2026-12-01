# Визуальный стиль и качество иллюстраций раскрасок Amazon KDP: что влияет на продажи и отзывы

Исследование выполнено 01.12.2026. Источники: первичные страницы KDP, профильные вендоры и две статьи с прямыми цитатами пользовательских обсуждений. Все числа от вендоров помечены как таковые; где доказательств нет, это явно указано в блоках Gaps. Прямые цитаты из отзывов Amazon получить не удалось (см. первый и четвёртый разделы).

## 1. Какие дефекты интерьера вызывают негативные отзывы и какие требования предъявляет KDP?

### Takeaway
Негатив концентрируется вокруг двух вещей: (а) физического качества книги (плотность бумаги, промокание, обрезка, размер картинки) и (б) пригодности самих линий для раскрашивания (слишком тонкие, разомкнутые контуры, серые заливки, низкое разрешение). Технический минимум KDP — 24+ страниц, 300 DPI, блед и gutter — является лишь входным билетом, а не гарантией качества [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements).

### Cited Findings
- KDP-гайдлайн (первичный источник) требует сообщать об AI-generated content при публикации и при републикации; определение см. раздел 4 — [KDP Content Guidelines](https://kdp.amazon.com/help/topic/G200672390).
- Сводка требований KDP от вендора: минимум 24 страницы; 300 DPI минимум, 600 DPI рекомендуется как потолок; 0,125 in блед, если artwork выходит на край; gutter 0,375 in для 24–150 страниц; не более 4 пустых страниц подряд в начале/середине и 10 в конце — [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements). **Вендорная сводка, а не дословный текст политики KDP** (первичная страница KDP эти числа не подтверждает в доступной нам выдержке).
- Минимальная толщина линии 0,75 pt (0,01 in ≈ 0,3 mm ≈ 3 px при 300 DPI); серые заливки не светлее 10%; transparency должна быть сведена (flatten) — [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements).
- Buyer-side правило: каждая раскрашиваемая область должна быть **замкнутой**, иначе её нельзя закрасить как один регион; маркеры и гелевые ручки промокают на бумаге KDP 50–61 lb, и «common complaint in coloring book reviews» — это bleed-through; надпись single-sided pages используется как selling point листинга — [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements). Формулировка про «common complaint» принадлежит вендору, а не массиву отзывов.
- Отзывы о раскрасках оценивают именно физический экземпляр: бумагу, промокание, размер изображений, кривые/обрезанные страницы; «Look Inside» не показывает плотность бумаги и поведение маркеров — [Book Illustration AI](https://bookillustrationai.com/blog/how-to-get-kdp-coloring-book-reviews).
- Вендорная оценка последствий низкого разрешения: 1024 px, растянутые до 2550 px, дают мягкие края и могут привести к 1-звёздочным отзывам типа «low quality» / «low resolution»; конвертация RGB→grayscale на стороне принтера может дать грязные серые края линий — [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books). **Оценка вендора, а не процитированный отзыв.**
- Растровые AI-линии размываются при увеличении; рекомендованный workflow — векторизация, ручная чистка рваных краёв, смыкание оборванных линий, удаление артефактов, отказ от тонких печатных рамок, один дизайн на страницу и пустая оборотная сторона — [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).

### Inferences
- Дефекты делятся на «до печати» (DPI, closed paths, white background, толщина линии) и «после печати» (бумага, промокание, обрезка). Вторую группу нельзя исправить иллюстрацией целиком: она решается разметкой single-sided и честным описанием в листинге [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/how-to-get-kdp-coloring-book-reviews).
- Требование «closed shapes» и жалоба «coloring books depend on clear boundaries» (раздел 4) — одно и то же ожидание покупателя, сформулированное с двух сторон: вендором и пользователями [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements); [The Cooldown](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/).
- Серьёзный QA перед сборкой PDF должен проверять не только «есть ли картинка», но и замкнутость контуров, отсутствие серых заливок и минимальную толщину линии в пикселях при целевом DPI [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).

### Gaps
- Прямые 1–3-звёздочные отзывы Amazon не получены: страницы отзывов возвращали 503/редирект на логин, поисковики — капчу, Reddit — 403. Формулировки «low quality», «common complaint» здесь — вендорные обобщения, а не проверенные цитаты [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books); [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements).
- Нет распределения частот типов жалоб по реальным отзывам; непонятно, какой дефект встречается чаще — промокание или тонкие линии.

## 2. Как толщина линии и плотность деталей зависят от аудитории и инструмента?

### Takeaway
«Bold and easy» — это не жанр только для детей, а измеримая спецификация: толстые линии, мало областей, много белого. Таблица ниже — вендорные рекомендации, но она даёт конкретные числа, которые можно заложить в промпты и проверять в QA [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).

### Cited Findings
- Таблица по возрасту (вендор): 2–4 года — 5–7 pt, 1–2 крупных объекта, 70–80% белого; 5–8 лет — 3–5 pt, 3–6 объектов, 55–65% белого; 9–12 лет — 2–3 pt, 6–12 объектов, 40–50% белого; подростки/взрослые — 1–2 pt, плотная композиция, 15–30% белого; пожилые/слабовидящие — 3–5 pt, 2–5 крупных объектов, 55–65% белого — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- 1 pt ≈ 4 px при 300 DPI; линии тоньше ~1 pt рискуют исчезнуть в печати — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- Инструмент сдвигает спецификацию: карандаши требуют ~+1 pt и более широких каналов между объектами; маркеры — более жирный контур, крупные зоны и односторонние страницы; цветные карандаши допускают −0,5–1 pt; гелевые ручки держат самые тонкие линии и плотный detail — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- Спец для крупной печати/пожилых: 3–5 pt чёрные контуры на белом, 2–5 крупных разделённых объекта, ни одной замкнутой области меньше ~0,5 in (12 mm), 55–65% белого, пустые обороты, 8.5×11 и широкий gutter; следует избегать «midnight»-страниц с белым по чёрному для слабовидящих — [Book Illustration AI](https://bookillustrationai.com/blog/how-to-design-large-print-coloring-book-for-seniors).
- Bold-and-easy как спецификация: контуры 3–5 px в печатном разрешении, 15–30 раскрашиваемых регионов против 80–150 у традиционных взрослых дизайнов, 20–45 минут на страницу против 4–8 часов у zentangle; драйверы — конверсия в thumbnail, маркеры, ощущение завершённости и публикация результата — [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp).
- Независимое подтверждение тренда: к 13.12.2024 четыре книги Coco Wyo были в топ-18 Amazon; признаки стиля — крупные изображения, милые существа и окружения, жирные линии, минимум мелочей; сообщество ценило снижение стресса/тревоги; одновременно шли споры вокруг AI, копирования и товарных знаков — [Book Riot](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies/).

### Inferences
- На одну книгу следует выбирать **одну** аудиторную спецификацию и не смешивать 1-pt взрослые страницы с 5-pt детскими внутри одного interior: иначе книга не попадает ни в одну категорию ожиданий [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- Для маркеров и senior-сегмента лимит «не меньше 0,5 in на замкнутую область» важнее общей плотности: он более прямо связан с жалобой на выход за линии [Book Illustration AI](https://bookillustrationai.com/blog/how-to-design-large-print-coloring-book-for-seniors); [The Cooldown](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/).
- При 300 DPI толщина в pt легко переводится в контрольную величину для генерации: pt × 4 = px; 0,75 pt ≈ 3 px — минимальный порог, который стоит проверять автоматически [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).

### Gaps
- Нет независимого эмпирического исследования, связывающего плотность деталей именно с звёздностью; все числа — рекомендации продавцов инструментов/шаблонов [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- Не найдено данных о том, как сокращение времени раскрашивания (20–45 мин) влияет на повторные покупки; это утверждение вендора [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp).

## 3. Какие подстили востребованы и насколько важна однородность стиля?

### Takeaway
Наиболее сильный рыночный сигнал из доступных — «bold and easy / cozy» (сделка Coco Wyo с Penguin Random House, присутствие в топе Amazon). Вендоры советуют держать один стиль на книгу; это мнение, но оно согласуется с практикой серийного брендинга обложек [Book Illustration AI](https://bookillustrationai.com/styles); [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

### Cited Findings
- Таксономия из 42 стилей делится на трендовые (bold and easy, cottagecore, kawaii, witchy, cozy/hygge, mushroom/fungi, affirmations), классические (mandala, zentangle, geometric, art nouveau, Celtic/Viking, stained glass, mosaic/tile, henna/mehndi), subject-driven (12) и genre/aesthetic (15, включая horror/macabre, sugar skulls, steampunk, cyberpunk, art deco retro, grayscale) — [Book Illustration AI](https://bookillustrationai.com/styles).
- **Мнение вендора**: книги в одном стиле продаются лучше смешанных, за исключением осознанных тематических миксов — [Book Illustration AI](https://bookillustrationai.com/styles).
- Рыночные сигналы bold-and-easy: о сделке Coco Wyo с Penguin Random House Children’s UK на шестизначную сумму объявлено 25.09.2024; паттерн бестселлера — 8.5×8.5 square, 40 дизайнов / 80 страниц KDP, «bold and easy» в заголовке; оценка JMC Colors — около 40% топ-50 составляют переиздания/secondhand — [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp). Оценка 40% — данных трекера, не Amazon.
- Независимое подтверждение: к 13.12.2024 четыре книги Coco Wyo в топ-18 Amazon; ключевые признаки — милые существа, жирные линии, минимальный микро-деталинг; обсуждались и издержки тренда — AI-подозрения, copycatting, товарные знаки — [Book Riot](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies/).
- Для серии обложки рекомендуется фиксированный wordmark, badge тома и заблокированная палитра из 4 цветов — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

### Inferences
- Выбор подстиля — это выбор и толщины линии, и плотности, и обложки одновременно: cozy/bold-and-easy диктует 3–5 px контур, 15–30 регионов и «kitchen-table» обложку [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp); [Book Illustration AI](https://bookillustrationai.com/styles).
- Если внутри книги несколько подстилей, риск — провалиться в «смешанный» bucket, который вендор считает проигрышным; безопаснее сделать тематический микс с единым визуальным языком [Book Illustration AI](https://bookillustrationai.com/styles).
- Сигналы тренда датированы 2024 годом; на декабрь 2026 мы не подтвердили актуальность топ-позиций свежими данными [Book Riot](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies/).

### Gaps
- Нет актуальных на 12.2026 данных BSR/бестселлер-листов и проверенных цифр продаж; доступные сигналы — сделка 2024 года и позиции на 13.12.2024 [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp); [Book Riot](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies/).
- Не найдено сравнения конверсии «один стиль» против «смешанный стиль»; это вендорное мнение без методологии [Book Illustration AI](https://bookillustrationai.com/styles).

## 4. Какие AI-артефакты замечают покупатели и как это бьёт по отзывам и раскрытию?

### Takeaway
KDP требует раскрывать AI-generated content и сохраняет это требование даже после существенной правки; AI-assisted раскрывать не нужно. Покупатели в процитированных обсуждениях реагируют не на «AI как таковой», а на конкретные визуальные сбои: лишние конечности, несмыкающиеся контуры, псевдотекст, «дешёвый» вид [The Cooldown](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/); [The Cooldown](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/).

### Cited Findings
- Дословно из первичного KDP: «We require you to inform us of AI-generated content (text, images, or translations) when you publish a new book or make edits to and republish an existing book through KDP. AI-generated images include cover and interior images and artwork. You are not required to disclose AI-assisted content» — [KDP Content Guidelines](https://kdp.amazon.com/help/topic/G200672390).
- «AI-generated: … If you used an AI-based tool to create the actual content (whether text, images, or translations), it is considered "AI-generated," even if you applied substantial edits afterwards» — [KDP Content Guidelines](https://kdp.amazon.com/help/topic/G200672390).
- Вендорное описание механики: бинарный чекбокс, внутренняя запись соответствия, без публичного бейджа и без заявленного влияния на рейтинг/роялти/категории; смешанные AI/человеческие страницы также требуют disclosure; со ссылкой на Copyright Office Part 2 — только промптинг не даёт авторской защиты — [Book Illustration AI](https://bookillustrationai.com/blog/kdp-ai-content-disclosure-coloring-books). **Влияние на ранжирование — утверждение вендора, не подтверждение Amazon.**
- Типовые промпт-ошибки: серая заливка примерно в 70% «голых» генераций (вендорная оценка со слабым доказательством); negative stack «no shading, no gray tones, no gradients, no shadows, pure black lines, flat 2D illustration, outline only»; бесполезные слова «beautiful / high quality / 8k / masterpiece»; один фокальный объект; явное aspect ratio; генерация сразу в 300 DPI и grayscale, а не 1024 px RGB; формулировка «coloring book page», а не «drawing of» — [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books).
- Стабильность стиля достигается seed lock, `--sref`, ControlNet или «style fingerprint»; иначе страницы в одной книге расходятся — [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books).
- Прямые цитаты пользовательских обсуждений (Reddit, процитированы в статье; **не отзывы Amazon**): «Ai has a definite style… she has three sleeves… his hands are weird looking»; «weird fingers, detailed that mesh into each other, pupils being different… "words" on the image aren't words»; «Most of them have awful "art" too, not worth the paper they're printed on»; «you have to really check reviews» — [The Cooldown](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/).
- Вторая подборка цитат: «This is awful because coloring books depend on clear boundaries!!»; «It defeats the purpose of a coloring book as a learning toy… invariably have to cross over lines or go out of bounds on a shape»; «Imagine being a kid trying to color this… They'll be upset»; «Even if we ignore the ethical debate of AI… it looks cheap» — [The Cooldown](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/).
- Ручная чистка AI-линий перед печатью (векторизация, смыкание контуров, удаление артефактов) описана как обязательный этап — [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).

### Inferences
- Претензия покупателя к AI-картинке — функциональная: «clear boundaries» и «cross over lines» — это те же самые требования к closed paths из раздела 1, только с точки зрения ребёнка с карандашом [The Cooldown](https://www.thecooldown.com/green-home/ai-coloring-book-reddit/); [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements).
- Раскрытие и качество — разные оси: чекбокс закрывает юридическую сторону, но не спасает от низкой оценки за «three sleeves» и псевдотекст [KDP Content Guidelines](https://kdp.amazon.com/help/topic/G200672390); [The Cooldown](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/).
- Если генерация идёт через AI, самая дешёвая страховка — зафиксировать стиль (seed/sref/fingerprint), гнать grayscale 300 DPI и ставить post-processing чек на замкнутость/серый — [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books); [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).

### Gaps
- Нет количественных данных о том, как disclosure влияет на продажи или звёздность; есть только вендорное утверждение об отсутствии публичного бейджа [Book Illustration AI](https://bookillustrationai.com/blog/kdp-ai-content-disclosure-coloring-books).
- Прямые отзывы Amazon с AI-жалобами не получены по тем же причинам, что и в разделе 1; цитаты выше — пользовательские комментарии, пересказанные журналистом [The Cooldown](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/).
- Оценка «~70% серых заливок» не имеет опубликованной методологии выборки [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books).

## 5. Как обложка влияет на конверсию листинга?

### Takeaway
Главное на обложке раскраски — читаемость в thumbnail и честная демонстрация содержимого; белая обложка на белом фоне Amazon «исчезает», а штрихкод и корешок регулируются отдельно [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

### Cited Findings
- Текст не должен быть размытым, обрезанным или выцветшим; обложки с короткой стороной <500 px не отображаются; светлые обложки сливаются с фоном Amazon — рекомендуется рамка 3–4 px среднего серого; title/subtitle/author/series должны совпадать с метаданными; нельзя писать цену и промо; текст на корешке — только от >79 страниц; зона штрихкода — Lower-right 2×1,2 in — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).
- Тест конверсии от вендора: уменьшить лицевую обложку до ~200 px — заголовок читается, subject опознаётся примерно за 2 секунды, края видны на белом — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design). Это эвристика, не A/B-эксперимент.
- На задней стороне полосы из 2–3 реальных страниц-образцов; A+ Content тоже может показывать страницы — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design); [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements).
- Серийные элементы (wordmark, volume badge, 4-color palette) перечислены как способ сделать тома узнаваемыми — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

### Inferences
- Обложка работает как образец товара: если на thumbnail не видно толщину линии и тему, покупатель не получает главного доказательства «bold and easy» [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design); [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp).
- Серая рамка 3–4 px и контрастный заголовок — дешёвый способ не проиграть в белом листинге, не меняя саму иллюстрацию [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

### Gaps
- Нет измеренного CTR/A/B-данных Amazon по обложкам раскрасок; тест 200 px/2 с — рекомендация вендора [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).

## 6. Итоговый спецификационный лист: что заложить в art style и QA

### Takeaway
Ниже — сжатый чек-лист со всеми числами, которые можно прямо превратить в параметры промптов, настройки библиотеки и автотесты. Все значения — из процитированных выше источников; где источник вендорный, это указано [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).

### Cited Findings
- **Формат/страницы**: trim 8.5×11 или 8.5×8.5; live area 7,88×10,50 in (2363×3150 px при 300 DPI) и 7,88×8,00 in (2363×2400 px) соответственно; 24+ страниц; gutter 0,375 in для 24–150 страниц; блед 0,125 in, если art идёт до края; ≤4 пустых подряд в начале/середине, ≤10 в конце — [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements); [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements). Толщина корешка ≈ страницы × 0,002252 in; текст на корешке только при ≥79 страницах — [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).
- **Разрешение/цвет**: 300 DPI минимум, 600 DPI рекомендуемый потолок; генерировать сразу в grayscale, не RGB, не 1024 px; flatten transparency; серые заливки ≥10%; белый фон; чистые чёрные линии без шейдинга/градиентов — [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books).
- **Линия в pt/px**: абсолютный минимум 0,75 pt ≈ 3 px при 300 DPI; детский 5–8 лет — 3–5 pt (12–20 px); 9–12 — 2–3 pt (8–12 px); взрослые — 1–2 pt (4–8 px); пожилые — 3–5 pt; малыши — 5–7 pt; bold-and-easy — 3–5 px в печатном размере — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age); [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp). Перевод pt→px (×4) — расчёт по правилу 1 pt ≈ 4 px [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- **Плотность**: 2–4 года — 1–2 объекта / 70–80% белого; 5–8 — 3–6 / 55–65%; 9–12 — 6–12 / 40–50%; взрослые — плотно / 15–30%; senior — 2–5 / 55–65%; bold-and-easy — 15–30 регионов против 80–150 у классики — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age); [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp).
- **Замкнутость**: каждая область замкнута; для маркеров и слабовидящих — ни одного региона <0,5 in (12 mm); один дизайн на страницу, пустая оборотная сторона, без «midnight» white-on-black — [Inkfluence](https://www.inkfluenceai.com/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/how-to-design-large-print-coloring-book-for-seniors); [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).
- **Промпт и стиль**: «coloring book page», outline only, flat 2D, negative: no shading/gray/gradients/shadows; без «8k/masterpiece»; один фокальный объект; aspect ratio указан явно; seed/sref/ControlNet/fingerprint для сквозной однородности; один подстиль на книгу — [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books); [Book Illustration AI](https://bookillustrationai.com/styles).
- **Обложка**: shortest side ≥500 px; рамка 3–4 px среднего серого на светлых обложках; метаданные совпадают; тест 200 px / ~2 s; 2–3 sample page на back cover; штрихкод в lower-right 2×1,2 in — [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design).
- **Disclosure**: чекбокс AI-generated при публикации и при каждом ре-паблише; действует даже после существенных правок; AI-assisted — без раскрытия — [KDP Content Guidelines](https://kdp.amazon.com/help/topic/G200672390).

### Inferences
- Минимальный проходной QA для каждой страницы: DPI ≥300, grayscale, белый фон, lines ≥0,75 pt, все контуры замкнуты, нет серых заливок, нет артефактов/псевдотекста, размеры в live area — комбинация источников выше [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements); [Book Illustration AI](https://bookillustrationai.com/blog/ai-prompt-mistakes-that-break-kdp-coloring-books); [ColoringBook.dev](https://coloringbook.dev/blog/fix-fuzzy-ai-line-art-300-dpi).
- Спецификацию аудитории нужно фиксировать до генерации: она одновременно задаёт pt, число объектов и долю белого, и её нельзя «подтянуть» постобработкой [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age).
- Рекомендуемый по доступным сигналам дефолт для взрослого KDP-сегмента — bold-and-easy/cozy: 3–5 px контур, 15–30 регионов, 8.5×8.5, 40 дизайнов, «bold and easy» в названии, серийная обложка — [Book Illustration AI](https://bookillustrationai.com/blog/bold-and-easy-coloring-books-amazon-kdp); [Book Riot](https://bookriot.com/bold-and-cozy-coloring-coco-wyo-controversies/); [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-cover-design). Это вывод по рыночным сигналам 2024 года, а не доказанная формула успеха в 2026.

### Gaps
- Итоговый лист не подтверждён свежими (12.2026) данными по бестселлерам и не содержит данных о том, какие из пунктов реально повышают звёздность; числа и пороги носят характер вендорных рекомендаций [Book Illustration AI](https://bookillustrationai.com/blog/coloring-book-line-weight-complexity-by-age); [BookCoversLab](https://bookcoverslab.com/blog/kdp-coloring-book-requirements).
- Прямые цитаты из отзывов Amazon и актуальный BSR-срез отсутствуют [The Cooldown](https://www.thecooldown.com/green-home/reddit-coloring-books-ai-art-print/).
