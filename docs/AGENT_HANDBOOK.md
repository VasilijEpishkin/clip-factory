# Clip Factory — карта репозитория для AI-агента

> После прочтения агент должен уметь ответить, чем в 2026 году делают фото- и видеоконтент, что из этого проверено в работе и как это поставить. Отвечай пользователю по-русски. Записи в каталоге описывают инструменты, а не их наличие на текущей машине.

## 1. Что это за репозиторий

Библиотека инструментов и рецептов медиапроизводства. Пять уровней, их нельзя путать:

1. **Наш код** — лежит в Git: `clip.py`, `scripts/*.py`, шаблоны `remotion/` и `hyperframes/`, ноутбук `colab/`.
2. **Зависимости** — ставятся локально: `uv sync`, `npm ci`, FFmpeg.
3. **Скиллы агентов** — SKILL.md из внешних репозиториев, `agent-stack/install.py` скачивает их на закреплённых ревизиях.
4. **Плагины и MCP** — подключаются в клиенте агента (Claude Code, Codex), авторизация на каждой машине своя.
5. **Внешние программы, модели и сервисы** — только запись в каталоге, пока статус не «установлен» или «используем».

## 2. Карта файлов

| Путь | Назначение |
| --- | --- |
| `catalog/tools.json` | Реестр инструментов: `id, name, type, section, status, url, purpose, note, install` |
| `catalog/archives.csv` | Открытые архивы: права, приоритет, API |
| `CATALOG.md` | Генерируется `scripts/catalog.py build`; руками не править |
| `scripts/catalog.py` | `build` / `check` / `search <слова>` |
| `scripts/studio_doctor.py` | Проверка окружения, ничего не ставит |
| `clip.py`, `test_clip.py` | Конвейер `fetch → transcribe → highlights → edit → qa` (+ `export` в 4K60) и тесты |
| `scripts/` | Наши инструменты; назначение каждого записано в каталоге (тип «наш скрипт») |
| `remotion/` | Remotion 4.0.484 + `@remotion/*`; шаблон `AiflPromo`, приватные сцены в `src/local/` (не в Git) |
| `hyperframes/` | HTML + GSAP → MP4 (`npx hyperframes doctor`) |
| `agent-stack/` | `sources.json` (ревизии скиллов), `install.py` |
| `colab/clip_factory.ipynb` | `clip.py` на Colab T4 |
| `docs/guides/` | Рецепты: ролик кодом, сценарий и спека, вычислительные машины, архивы и права, установка, агенты, архитектура |
| `docs/research/` | Разборы: каналы, рилсы, подборки ComfyUI / VSR / Open Source Higgsfield, ревизия GitHub stars |
| `docs/history/` | Закрытые подходы (мост Gemini) |

## 3. Как подобрать инструмент

1. `python3 scripts/catalog.py search <задача>` или нужный раздел в `CATALOG.md`.
2. Начинать со статуса **используем**: это проверено в готовых роликах. Следующие по надёжности — «установлен», затем «пробовать». Инструменты со статусом «изучить» прочитаны только по README.
3. Машину выбирать по [compute-routing.md](guides/compute-routing.md): ноутбук с 6 ГБ VRAM, Colab T4 или TPU-CPU, платное облако — только с подтверждением.
4. Как собрать ролик целиком: [video-recipe.md](guides/video-recipe.md) и [script-and-spec.md](guides/script-and-spec.md).

Внимательно с похожими записями: `neuregex/freefield` и `droppedmyza/freefield` — разные проекты. LTX-2.5 генерирует видео, а не апскейлит его. Часть источников MOSS/VSR (Civitai, Reddit, Pastebin) не читалась, их описание в заметке не проверено.

## 4. Установка ядра

Git, Python 3.11+, `uv`, FFmpeg/ffprobe с libass, Node.js 22+. На Windows через WSL2. Подробности — [installation-ru.md](guides/installation-ru.md).

```bash
uv sync
(cd remotion && npm ci)
(cd hyperframes && npm ci)
python3 agent-stack/install.py .
python3 scripts/studio_doctor.py --json
.venv/bin/python -m pytest -q test_clip.py
```

Конвейер Shorts: `clip.py fetch URL --id demo`, затем `transcribe`, `highlights`, `edit`, `qa` с тем же `demo`. Результат появится в `out/demo/`. Для кадрирования нужна модель BlazeFace в `tools/`, для `highlights` — настроенный Claude, Codex или Hermes. В Colab шаг `highlights` идёт через `google.colab.ai`. Замер на T4: на 16-минутное видео транскрипция заняла 76 с, монтаж — около минуты на ролик.

## 5. Как отвечать пользователю

- Разделяй: наш код, скиллы, плагины и MCP, внешние программы и модели, облачные сервисы.
- Предлагай **один путь** под задачу и ОС. Не предлагай ставить всё сразу.
- Если в каталоге стоит «используем», а на машине инструмента нет, проверь это через `studio_doctor.py` и скажи пользователю прямо.
- Новый инструмент или смена статуса: правь `catalog/tools.json`, затем запускай `scripts/catalog.py build`.

## 6. Ограничения

- В Git нельзя класть секреты, cookies, токены, `.mcp.json`, исходные медиа, веса, рендеры и приватные сцены.
- Без подтверждения нельзя: автопубликации, платные вызовы, запуск непроверенного чужого кода.
- Чужой скилл или плагин ставится только после `vetting-skills` и с закреплённой ревизией.
