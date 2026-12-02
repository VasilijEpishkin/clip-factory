# Clip Factory — библиотека инструментов для фото- и видеоконтента

Справочник того, **чем и как сейчас делают медиаконтент**: программы, модели, ноды ComfyUI, скиллы и плагины для AI-агентов, MCP-серверы, облачные сервисы и наши собственные скрипты. У каждой записи указан статус: проверено в готовых роликах, установлено, кандидат или только изучено.

**→ [CATALOG.md](CATALOG.md) — каталог: 189 инструментов в 16 разделах плюс 87 открытых архивов.**

## Как пользоваться

| Хочу… | Куда смотреть |
| --- | --- |
| Найти инструмент под задачу | [CATALOG.md](CATALOG.md) или `python3 scripts/catalog.py search <слова>` |
| Понять, как собрать ролик целиком | [Рецепт Short кодом](docs/guides/video-recipe.md) · [Сценарий и видео-спека](docs/guides/script-and-spec.md) |
| Нарезать Shorts из длинного видео | [`clip.py`](clip.py) · [пошагово](docs/guides/long-video-to-shorts.md) |
| Выбрать машину (ноутбук / Colab T4 / TPU / облако) | [Маршрутизация по мощностям](docs/guides/compute-routing.md) |
| Найти легальные исходники (архивы, PD) | [Архивы: права и доступ](docs/guides/archive-sources.md) · раздел архивов в каталоге · `scripts/archives.py` |
| Подключить агента (Claude Code, Codex, Hermes) | [Агенты](docs/guides/agents-ru.md) · [AGENTS.md](AGENTS.md) |
| Установить базовое окружение | [Установка](docs/guides/installation-ru.md) |
| Почитать разборы чужих приёмов | [docs/research/](docs/research/) |

## Устройство репозитория

| Путь | Что там |
| --- | --- |
| [`CATALOG.md`](CATALOG.md) | Каталог, генерируется из реестра, руками не правится |
| [`catalog/tools.json`](catalog/tools.json) | **Реестр инструментов — единственный источник правды** |
| [`catalog/archives.csv`](catalog/archives.csv) | Реестр открытых архивов (права, API) |
| [`scripts/`](scripts/) | Наши скрипты: подготовка картинок, вырезка, прорисовка линий, озвучка с таймингами, дубляж, синтез подложки, поиск по архивам, скан ниши, каталог |
| [`clip.py`](clip.py) | Конвейер «длинное видео → Shorts»: транскрипт, выбор фрагментов, кадрирование по лицу, субтитры, QA |
| [`remotion/`](remotion/), [`hyperframes/`](hyperframes/) | Движки «видео кодом» с закреплёнными версиями и шаблоном |
| [`agent-stack/`](agent-stack/) | Установщик скиллов на закреплённых ревизиях (`sources.json`) |
| [`colab/`](colab/) | Ноутбук для Colab (GPU T4) |
| [`docs/guides/`](docs/guides/) | Рецепты и инструкции |
| [`docs/research/`](docs/research/) | Разборы каналов, рилсов и подборок инструментов |
| [`docs/history/`](docs/history/) | Закрытые подходы (для справки) |

Рабочие материалы (`work/`, `out/`), приватные сцены (`remotion/src/local/`), модели, ключи и куки в Git не попадают.

## Как пополнять каталог

1. Добавить запись в `catalog/tools.json`. Поля: `id`, `name`, `type`, `section`, `status`, `url`, `purpose`, при необходимости `note` и `install`. Допустимые значения перечислены в начале `scripts/catalog.py`.
2. `python3 scripts/catalog.py build`: скрипт проверит реестр (дубли, неизвестные разделы и статусы, битые локальные пути) и пересоберёт `CATALOG.md`.
3. Чужой скилл или плагин ставить только после проверки (`vetting-skills`: SkillSpector + SkillEvaluator) и с ревизией, закреплённой в `agent-stack/sources.json`.

Статус меняется по факту. **используем** ставится только после применения инструмента в готовом ролике. Если инструмент проверили и отказались, статус **отклонён**, причина записывается в `note`.

## Быстрый старт

```bash
git clone https://github.com/VasilijEpishkin/clip-factory.git && cd clip-factory
uv sync                                   # Python-окружение (faster-whisper, MediaPipe, OpenCV…)
(cd remotion && npm ci)                   # видео кодом
python3 agent-stack/install.py .          # скиллы агентов
python3 scripts/studio_doctor.py          # что есть на этой машине
.venv/bin/python -m pytest -q test_clip.py  # тесты clip.py
```

Устанавливать весь каталог не нужно. Тяжёлые программы (ComfyUI, Blender, модели) ставятся под конкретную задачу.

**Безопасность:** не коммитить ключи API, OAuth-токены, cookies, чужие исходники и веса моделей. Платная генерация и публикация — только с подтверждением владельца.
