# Архивы как исходники: права, доступ, спрос (24.11.2026)

## Три архива

| Архив | Что внутри | Как скачивать | Права для монетизируемого YouTube |
|---|---|---|---|
| **Wellcome Collection** (wellcomecollection.org) | Медицина, анатомия, алхимия, гравюры, рукописи, фото | Открытый API: `api.wellcomecollection.org/catalogue/v2/images?locations.license=pdm`, картинки через IIIF в полном разрешении | Из 123 527 картинок (проверено через API): PDM 73 982 и CC0 839 — свободны; CC BY 17 652 — можно с указанием автора; **CC BY-NC 4 201 и In copyright 26 816 — не брать** |
| **Science History Institute** (digital.sciencehistory.org; archives.sciencehistory.org — только описи, без сканов) | Химия, лаборатории, приборы, реклама, фото, рукописи | Через сайт; фильтр «Copyright Free Only». Машинный доступ описан на странице About | Брать только «Public Domain Mark» и «No Known Copyright». Институт прямо пишет, что не даёт разрешений и проверка прав на пользователе |
| **Source Library** (sourcelibrary.org) | 71 тыс. старых книг, 252 тыс. иллюстраций, ИИ-переводы на английский | JSON API: `/api/search?q=...`, `/api/books/ID/quote?page=N`; описание в `/llms.txt`. Анонимно — дневной лимит | Оригиналы — public domain. **Их переводы и транскрипции — CC BY-NC-SA 4.0**: короткие цитаты в коммерческой работе разрешены, озвучивать книгу целиком их переводом нельзя. Массовая выгрузка и обучение моделей — платно. Использовать как поиск и проверку, а для сценария брать перевод в public domain или делать свой с оригинала |

**Ключи (01.12.2026, в `.env`):** `DATAGOV_API_KEY` (api.data.gov → Smithsonian Open Access, CC0), `EUROPEANA_API_KEY`, `BHL_API_KEY`. Источники `si`, `europeana`, `bhl` в `scripts/archives.py`. Без ключа работают: wellcome, met, cleveland, rijks (Rijksmuseum, Linked Art API), nga (National Gallery of Art: CSV открытых данных кешируется в work/research/archives/nga/ при первом поиске, около 175 МБ), nasa, ia, iav (кинохроника Prelinger и FedFlix), commons, sourcelibrary, shi. Art Institute of Chicago и Openverse закрыты Cloudflare (03.12.2026). Если ключа нет в `.env`, режим `all` пишет об этом в строке источника и продолжает поиск по остальным.

**Доступ — через API, не через браузер** (решение владельца 01.12.2026): `python3 scripts/archives.py search <all|источник> "<запрос>" [--download DIR]` (`all` опрашивает все 14 источников параллельно; первый поиск nga дольше — скачивает CSV) — фильтрует лицензии и пишет `.json` с источником. Браузер — только для сайтов без API (loc.gov: API за Cloudflare; lindahall.org, computerhistory.org, library.si.edu), и каждую открытую вкладку агент (и Hermes, и субагенты) закрывает сам.

Правило: к каждому исходнику записывать ссылку, лицензию и автора в `01_sources/` проекта на Диске, а в описание ролика добавлять строку «Images: Wellcome Collection (PDM / CC BY)».

## Спрос на YouTube

Скан `work/research/niche/scan_archives_2026-11-24.json` (15 запросов, США, 90 дней):

| Тема | Shorts: медиана / хиты малых каналов | Длинные: медиана / хиты малых каналов |
|---|---|---|
| История науки, истории учёных | 57 тыс. / 18 | 82 тыс. / 7 |
| Старые книги и рукописи | 19 тыс. / 8 | 29 тыс. / 8 |
| Алхимия, оккультная история | 1,8 тыс. / 10 | **170 тыс.** / 8 |
| История медицины | 2,5 тыс. / 6 | 7 тыс. / 1 |
| Старые изобретения | 2 тыс. / 6 | — |
| *Для сравнения: инженерия «как устроено»* (скан 23.11) | *400 тыс. / 60* | *25 тыс. / 7* |

Что пробивает:
- **История, ведущая к механизму:** *Remarking History* «Demon Core» — 13,7 млн; *Master of 3D* «Why did old soda bottles have a rounded bottom?» — 979 тыс. при 625 подписчиках; *HowTheyDidIt!* «How Ancient Egyptians Drilled Solid Granite» — 733 тыс.
- **Длинный пересказ старой книги от первой до последней страницы:** *The Buried Library* (Book of Enoch, 1,8 млн, 59 мин), *Deep Past* (шумерские тексты, 494 тыс., 97 мин, канал 2026 года).

Вывод: «архивная история» как отдельная ниша в Shorts слабее инженерии в 7–20 раз. Работает как **угол подачи** внутри «How things really work» и как длинный формат.

## Как встроить в канал 1

1. **Рубрика Shorts «How they figured it out»:** старая гравюра или схема → «вот как это поняли тогда» → 3D-механизм из Blender → как это работает сейчас. Архивная картинка — хук и подпись «real 1556 engraving», 3D — объяснение.
2. **Фирменный стиль:** гравюры, анимированные в 2.5D (вырезание слоёв через Rembg/SAM, параллакс и камера в Blender или Remotion), с переходом гравюры в 3D-модель. Ни у кого из найденных победителей такого нет.
3. **Длинные 15–30 мин «Inside the book that…»:** иллюстрированный разбор научной книги с машинами и механизмами. Кандидаты (оригиналы в public domain, сканы проверить в Wellcome / Source Library):
   - Agricola, *De re metallica* (1556): горные машины, насосы, вентиляция; английский перевод Гувера 1912 г. в public domain;
   - Hooke, *Micrographia* (1665): первые рисунки под микроскопом;
   - Vesalius, *De humani corporis fabrica* (1543): анатомия как инженерия тела;
   - Ramelli, *Le diverse et artificiose machine* (1588): 195 машин, книжное колесо.

Не брать: «медицинские ужасы прошлого» и оккультную мистику ради кликов. Это другая аудитория, а медицинские темы повышают риск ошибок.

## Доступ по API (подключено 24.11.2026)

`scripts/archives.py`: поиск и скачивание только свободных единиц. К каждой картинке рядом кладётся `.json` с источником, лицензией и ссылкой.

```bash
python3 scripts/archives.py search all "water pump" --limit 5          # обзор по всем архивам
python3 scripts/archives.py search wellcome "water pump" --limit 10 --download work/research/archives/<тема>
python3 scripts/archives.py harvest-shi   # один раз: выгрузка Science History в work/research/archives/shi.jsonl
```

| Источник | Ключ | Как работает | Ограничения |
|---|---|---|---|
| `wellcome` | не нужен | Catalogue API + IIIF в полном разрешении, фильтр PDM/CC0/CC BY на стороне API | — |
| `shi` (Science History) | не нужен | Их поиск закрыт антибот-защитой (403), поэтому метаданные выгружаются через OAI-PMH и ищутся локально; в записи есть права и прямая ссылка на полный скан | Индекс обновлять повторной выгрузкой |
| `sourcelibrary` | не нужен | JSON API; плюс MCP-сервер `sourcelibrary` в `.mcp.json` (работает с новой сессии) | Переводы CC BY-NC-SA: только цитаты. Анонимный дневной лимит |
| `ia` (Internet Archive) | не нужен | Книги до 1930 года (общественное достояние в США) | Картинки вырезать из скана самим |
| `nasa` | не нужен | images.nasa.gov, фото и видео | Часть материалов от сторонних авторов: смотреть подпись |
| `met` | не нужен | CC0-объекты, поиск работает | Картинки закрыты антибот-защитой: скачивать через браузер |

Можно добавить позже (нужен бесплатный ключ): Smithsonian Open Access (api.data.gov), Biodiversity Heritage Library, Europeana, DPLA (в нём, кроме прочего, все записи Science History).
