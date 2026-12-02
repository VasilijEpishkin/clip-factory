# Clip Factory — ориентация агента

Репозиторий — **библиотека инструментов для фото- и видеоконтента**. Каталог лежит в `catalog/tools.json` (источник правды) и `CATALOG.md` (генерируется). Подробная карта — [docs/AGENT_HANDBOOK.md](docs/AGENT_HANDBOOK.md). Пользователю отвечай по-русски.

- «Чем сделать X?»: `python3 scripts/catalog.py search <слова>` или раздел в `CATALOG.md`. Статус говорит, что проверено: **используем** > установлен > пробовать > изучить; **отклонён** — с причиной.
- Запись в каталоге не значит, что программа установлена на этой машине. Проверка: `python3 scripts/studio_doctor.py --json`.
- Новый инструмент: сначала запись в `catalog/tools.json`, затем `python3 scripts/catalog.py build`. `CATALOG.md` руками не править.
- Чужие скиллы и плагины ставить только после `vetting-skills` (SkillSpector + SkillEvaluator) и закреплять ревизию в `agent-stack/sources.json`.
- Наши скрипты лежат в `scripts/`, их назначение записано в каталоге (тип «наш скрипт»). Новый переиспользуемый скрипт клади туда же и добавляй в реестр.
- В Git не попадают: ключи, OAuth, cookies, `.mcp.json`, модели, `work/`, `out/`, приватные сцены `remotion/src/local/` и ассеты эпизодов в `remotion/public/`.

## Видео кодом (Remotion)
- Шаблон в git: `remotion/src/` (`aifl/`, `themes/`), точка входа `src/index.ts`.
- Приватные композиции лежат в `remotion/src/local/` (своя точка входа `src/local/index.ts`). Если эта папка есть, `remotion.config.ts` подхватывает её сам, так что `npx remotion render <id>` работает как обычно.

## Разбор видео и рилсов по ссылке (MCP `video-analyzer`)
- **OCR всегда с `ocrLanguage: "rus+eng"`** (по умолчанию `eng+por`, кириллица превращается в мусор). В CLI: `--ocr-language rus+eng`.
- На графиках и стилизованном тексте OCR не доверять: открывать сохранённые кадры как картинки и читать подписи, ники и ссылки напрямую.
- Предупреждение «video may be DRM-protected» ложное. Ссылки чистить от трекинга: `https://www.instagram.com/reel/<id>/`.
- Без MCP: `npx -y mcp-video-analyzer@latest analyze <url> --ocr-language rus+eng`. Длинные ролики идут дольше 5 минут.
- Выжимка: о чём ролик, шаги и правила, цифры, инструменты и ссылки, реклама. Заявленные результаты помечать как непроверенные.

## Окружение (WSL2)
- WSLg нестабилен, окна из WSL не открываются. Вход в аккаунты делать в браузере Windows, куки экспортировать в `cookies.txt` (Netscape, в git не класть).
- Blender запускать на Windows без окна: `blender.exe -b -P scene.py`. Выбор машины под задачу: [docs/guides/compute-routing.md](docs/guides/compute-routing.md).
